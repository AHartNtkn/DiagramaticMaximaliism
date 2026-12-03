# Q117 resolution: generated root-coordinate proof diagrams and checked interactions

## 1. Result and exact scope

**Q117 is resolved for a published semialgebraic fragment by a complete construction, an independently structured checker, and a runnable implementation.** The construction derives a finite atlas, its exact root selectors and coordinates, visible sign inferences, and source-preserving interactions from the subject and task. The designer supplies no chart, marked figure, parametrization, proof DAG, or repair rule.

The result is relative to an explicit **root-line diagram language**. Its primitives are exact polynomial arithmetic, ordered real roots, number-line marks, multiplicity, sector interpolation, polynomial identities and Boolean inference. It does not assert that every useful mathematical explanation has this form, that its diagrams are minimal, or that a learner will find them intuitive. Those stronger assertions are not prerequisites hidden in the theorem.

The implemented input fragment is:

1. Finitely many dimensionless real coordinates, a finite closed rational interval for each, and an arbitrary quantifier-free Boolean formula of rational polynomial equalities and inequalities defining the subject. Degenerate coordinate intervals and empty subjects are supported. Strict boundaries can be imposed by the formula.
2. A separate hypothesis formula and a uniform proof task, polynomial value task, or existential witness task. The supplied additional counting mode has one parameter and one final coordinate, with arbitrary polynomial classifiers of legal states.
3. A finite list of partial polynomial-map edits or constant partial assignments. Both are specified by exact formulas on source states; their domain conventions are explicit below. General semialgebraic update graphs are outside the executable edit syntax.

The construction has no declared degree or dimension cutoff. Its mathematical semantics quantifies over all real source states. Its runnable interface accepts finite exact rational or real-algebraic values. A timeout or resource interruption supplies no nonexistence theorem.

The package requires only Python's standard library. `README.md` gives replay commands; `SCHEMA.md` gives the full input language. The original request is preserved as `REQUEST.md`.

## 2. What is generated, and what is supplied by the language

The following division accounts for the construction work.

| Supplied by the designer | Generated from that input |
|---|---|
| Source variables, rational polynomial model, window and units | Coordinate order, complete projection-polynomial families and their exact root structure |
| Task and separate hypotheses | Legal proof cells, task sign inferences, counterexample or witness when appropriate |
| Named source edits and their formulas | Exact edit domains, hypothesis-preservation checks, target completion sets and translated display updates |
| Optional initial state | Its exact generated chart and every free coordinate needed to recover it |
| No geometric hints | Root marks, multiplicities, chart paths, root-relative coordinates, default affine views and SVG placement |

The fixed language supplies the **general** operations “isolate all roots of this univariate polynomial,” “select the kth distinct real root,” “interpolate between consecutive roots,” and “infer polynomial sign from root order.” None accepts an arbitrary theorem as a geometric primitive. Their inputs are the polynomial data actually derived from the subject/task. Exact real-root construction is a substantial mathematical prior, and is explicitly charged to the language.

An optional generic identity production eliminates a variable from a source equation of the form

$$E=a v+B,\qquad a\in\mathbb Q\setminus\{0\},$$

where B does not depend on v. It substitutes v=−B/a into a task polynomial T, producing R and an exact polynomial M with

$$T=R+ME.$$

The producer searches eligible source equations and variable positions; it does not dispatch on an example name. The checker independently verifies the source equality, constant nonzero pivot, substitution and identity. This discovers the square reason in the parabola control. It is an algebraic construction production, not an input auxiliary figure.

The layout convention—stacked root lines and an exact chart-coverage table—is fixed. The polynomials, roots, coordinates, branch marks and inference rows placed in that layout are outputs. No human usability result is inferred from the layout's existence.

**Exhaustion.** The main procedure is a terminating constructive algorithm, not bounded candidate enumeration. It constructs every cell required by its full projection/lifting rule. An optional simplifier searches a finite set of generated projection sign atoms for a compact counting condition; failing to find one leaves the exact interval union intact. Stopping any computation early is an unfinished computation, not an obstruction to diagrams in another language.

## 3. One source and one meaning throughout

Let x denote the original source tuple, let W be the supplied rational coordinate window, and let M be the model formula. Define

$$S=\{x\in\mathbb R^n:W(x)\land M(x)\}.$$

The uniform task is

$$\forall x\in S,\quad H(x)\Rightarrow P(x).$$

H is kept separate from S. An edit may stay in the subject while leaving H. In that case a conditional theorem remains a theorem, while its applicability and the current truth of P may change.

All coordinates in the executable format are explicitly dimensionless. Physical quantities must be normalized before this input is submitted; no implicit conversion is invented. Every generated affine view records its source coordinate, rational scale and offset, unit, and exact image of the original window. Coordinate permutation is recorded and inverted when reading the source.

The producer forms a finite polynomial list from the source, window, hypothesis, task and edit obligations. For polynomial edits, it also forms the required source/hypothesis/task pullbacks. It constructs a full sign-invariant cylindrical algebraic decomposition (CAD) for this list. The complete coefficient/reductum/principal-subresultant projection theorem handles degree drops and polynomials that become identically zero on a lower-dimensional parent cell. This is the classical mathematical substrate, not a new decision procedure claimed here. [1, Theorem 3.9 and Corollary 3.10; 2, §2.1.2]

The resulting cells partition all of real coordinate space. A cell is legal precisely when its sign data satisfy the **original** S formula. This defines the chart domains; no sample-dependent replacement domain is introduced.

### 3.1 Exact generated chart coordinates

Fix a legal CAD leaf C. At coordinate level j, the preceding coordinates belong to one parent cell B. The producer's actual lifting-polynomial list defines continuous ordered distinct root functions

$$r_1(u)<\cdots<r_k(u),\qquad u\in B.$$

Their meanings are “the ith distinct real root of this produced polynomial union at prefix u.” They are not cached root values at a single sample. Indexed sections have first-order semialgebraic definitions; no radical formula is required. [1, Theorem 3.1]

Each step on C's path is either:

- a section, setting the next source coordinate to r_i(u); or
- a sector, setting it strictly between two consecutive roots.

The source-window polynomials occur in the decomposition. Consequently every sector on a legal leaf's path is bounded by two finite roots. At such a sector introduce the generated free coordinate

$$\lambda_j=\frac{x_j-r_i(u)}{r_{i+1}(u)-r_i(u)}\in(0,1).$$

The inverse operation is

$$x_j=(1-\lambda_j)r_i(u)+\lambda_jr_{i+1}(u).$$

A section consumes no free coordinate. Thus C has a generated map

$$d_C:(0,1)^{\dim C}\longrightarrow C.$$

The zero-dimensional domain is the singleton empty tuple.

**Proof of the chart claim.** Induct on coordinate levels. A section's exact root ordinal determines one coordinate at the already recovered prefix. A sector's distinct finite boundaries have positive difference, so its interpolation and normalization formulas are inverse. Every free parameter strictly between zero and one gives a coordinate in that sector. The same reasoning recovers each input parameter after decoding. Hence d_C is bijective, its inverse is the stated normalization, and both maps are continuous and semialgebraic on their respective domains. No extra unreported restriction on the parameter tuple is needed. The number of sector steps is exactly the cell dimension. ∎

The legal display state is the pair

$$z=(C,\lambda),\qquad\lambda\in(0,1)^{\dim C}.$$

It denotes **one source state** d_C(λ). The chart identity C alone denotes an equivalence class. These promises are deliberately different. At a curve intersection, two paths reaching the same source tuple do not create two source states: the CAD assigns the tuple to one lower-dimensional cell. A history-dependent branch would have to be part of the source specification.

The three generated affine overlays are additional readings, with their own invertible maps. They do not replace the complete chart witness.

### 3.2 The finite abstraction and its exact transfer rule

The map sending a source state to its CAD cell forgets its position within that cell. It is nevertheless adequate for any Boolean formula in the polynomial sign atoms used in the decomposition, because each atom is constant on each cell.

Therefore a finite table of cell signs decides the uniform task. This conclusion uses **proved sign invariance and complete coverage**, not the fact that a finite collection of samples returned true. By contrast, a polynomial's numerical value need not be constant in a cell. Value mode evaluates the expression at the actual source tuple, retaining λ. The tests exhibit two states in the same chart with values 1/16 and 1/4; replacing either by the cell sample would be rejected behavior.

## 4. The visible inference

Let p(z) be one nonzero specialized real polynomial. Let a be its actual leading coefficient after specialization, and let

$$r_1<\cdots<r_k$$

be every distinct real root, with multiplicities m_i. For a point z that is not a root,

$$\operatorname{sgn}p(z)=\operatorname{sgn}(a)\,(-1)^{\sum_{r_i>z}m_i}.$$

At a root, the sign is zero.

**Proof.** At sufficiently large positive arguments, the polynomial has the sign of a. On a root-free interval it cannot change sign. At a root of multiplicity m, write p(z)=(z−r)^m h(z), with h(r)≠0. Crossing the root reverses the sign exactly when m is odd. Moving from positive infinity to the marked point gives the formula. ∎

The generated figure exposes:

1. The polynomial actually being evaluated, and any checked source-equation identity used to replace it.
2. Every real root, its exact descriptor, order and multiplicity.
3. The current source coordinate's exact order/equality relation to those roots.
4. The effective leading sign and the number of odd crossings to the right.
5. The resulting sign multiplication and its relation to the requested atom.
6. A global table covering every legal chart, with H and the task signs on that entire chart.

The figure can be inspected without accepting a computed “true” label as the inference. In the parabola example the learner sees a positive leading sign and one root of even multiplicity, together with the exact identity connecting that polynomial to y−2. The uniform table and independently checkable root stacks establish that no legal parameter region was omitted.

Multiplicity is computed by exact derivative evaluation at the selected root. Completeness of the root list is established by a squarefree polynomial and a Sturm chain with rational isolating intervals. The number of isolators equals the difference of sign variations at negative and positive infinity. Each interval has exactly one root and no endpoint root; the intervals are disjoint and ordered. The actual Sturm identities and coefficients are saved in the artifact.

Two exceptional cases are separate rules. A nonzero constant has no roots and its own sign. An identically zero specialized polynomial has sign zero everywhere; it is **not** assigned a finite list pretending to enumerate all its zeros. Degree drops use the specialized leading coefficient, and all real roots are counted even when they lie outside the source window or a convenient visual clip.

SVG positions are approximate. Exact root ordinals, algebraic values, equality tests and sign calculations determine the result. Distinct exact roots retain separate ordinal labels if their screen positions coincide. A finite raster is not claimed to distinguish every real state. The executable observer can inspect finite exact algebraic records; arbitrary unencoded real inputs are outside a finite machine's interface.

## 5. Compiling the interactions

### 5.1 Polynomial maps and their exact domain

An input map supplies every coordinate of a polynomial update f and an optional guard G. The published partial-map semantics is

$$D_f=\{x\in S:G(x)\land f(x)\in S\}.$$

This convention is established by the input format. It is not a later modification of a different promised domain. The compiler additionally reports whether G already guarantees f(x)∈S, and gives a counterexample when it does not. An out-of-domain request preserves the current state and reports the attempted target; it does not clip or repair it.

Let Enc be the unique generated chart encoding and Dec its inverse. The compiled chart operation is

$$\widehat f=\operatorname{Enc}\circ f\circ\operatorname{Dec}.$$

For an affine overlay A, the producer's actual scales and offsets determine the separately compiled polynomial update

$$f_A=A\circ f\circ A^{-1}.$$

The checker expands these polynomial expressions and verifies their identity. The runtime evaluates the actual generated chart decoder and actual translated overlay formula. Its replay record records the source readings from the different paths and compares them by exact algebraic equality.

For every x∈D_f,

$$\operatorname{Dec}(\widehat f(\operatorname{Enc}(x)))=f(x),$$

and

$$A^{-1}(f_A(A(x)))=f(x).$$

These are equalities of original source tuples, not equality of diagram identifiers or displayed answer labels.

The compiler separately decides

$$\forall x\in D_f,\ H(x)\Rightarrow H(f(x)).$$

When it holds, a proved conditional theorem remains applicable after the edit. When it fails, an exact source witness is supplied. The theorem's uniform verdict, the current H flag, the current P flag, chart transition, and recomputed root evidence are distinct output fields.

The atlas is fixed and finite. The interaction classifies the **actual target** after an edit. It does not repeatedly refine the atlas until each chart has one successor chart. Such a refinement need not terminate: partial doubling and a cut at 1/2 generate preimage cuts at 1/4, 1/8, and so on. Target classification avoids that requirement.

### 5.2 Partial assignments and explicit witnesses

A constant assignment fixes specified target coordinates and leaves the others free under S. Its target set is exactly

$$T_e=\{t\in S:t_v=a_v\text{ for each assigned }v\}.$$

The compiler substitutes the assigned constants into the **actual bound source formula** and decomposes the remaining variables. Every zero-dimensional legal target cell supplies one exact completion. A positive-dimensional legal target cell proves a continuum of completions.

- If T_e is empty, the edit is outside its domain.
- If T_e is a singleton, the transition is deterministic.
- Otherwise the interaction reports ambiguity and keeps the current state until an explicit target witness is selected.

The selected target is carried through its actual generated chart and decoded again. Multiple target states are never collapsed by taking the first solver sample. In a continuum, listed samples are expressly samples, and a complete submitted witness is checked against the target relation.

An arbitrary witness is permitted for an existential **task** because that task asks for one. It is not permitted to replace a previously selected source state in a deterministic edit.

### 5.3 Exact criterion for dropping information

Let q:S→Q be an observation, and let f:D→S be a partial deterministic edit. An exact descended partial operation on q(S), with faithful enabledness, exists if and only if:

$$q(x)=q(y)\Rightarrow(x\in D\iff y\in D),$$

and

$$x,y\in D\land q(x)=q(y)\Rightarrow q(f(x))=q(f(y)).$$

**Proof.** A descended operation has one domain and one result for each observation, proving necessity. Conversely define its domain as q(D), and its result at q(x) as q(f(x)). The first condition makes enabledness independent of the chosen preimage; the second makes the result independent of it. ∎

If the promise is only a reading r after the edit, replace the second output q by r. These obligations are first-order polynomial statements when the maps and domains are semialgebraic, so exact quantifier elimination can decide them. [2, §2.1]

Enabledness cannot be omitted. On S=[−1,1], let q(x)=x² and let f(x)=0 be declared only for x≤0. All enabled outputs have the same observation. But x=−3/4 and x=3/4 display the same q and have different enabledness. A quotient-only interface cannot implement that partial operation faithfully.

## 6. End-to-end theorem

**Theorem.** Fix the input fragment of §1, the exact semantics of §§3–5, and the declared root-line language. Assume correct exact rational/selected-real-algebraic arithmetic, Sturm root isolation, and the full projection/lifting theorem. With no external resource cutoff, the supplied construction terminates and produces an atlas and interaction satisfying the following statements.

1. Every real legal source state has exactly one chart encoding. Each chart's declared open-cube domain decodes bijectively onto its legal source cell. Every unit, coordinate permutation, source-window bound, root branch and exceptional section used by the decoder is explicit.
2. Every produced task sign inference denotes the original task on that same source state. Optional equation reductions preserve the particular task polynomial by a checked identity. Uniform truth is equivalent to truth on every legal H-cell; a false uniform task has an exact algebraic counterexample.
3. Value mode reads the actual state; witness mode returns a state satisfying the actual source, H and witness condition, or proves that no such state exists. In counting mode, complete root sections and sectors give exact counts on every real parameter in the certified parameter cell.
4. Every accepted polynomial edit commutes with chart encoding/decoding and with every checked affine overlay on exactly its published partial domain. Hypothesis preservation, state-specific verdict changes and changes of proof chart are reported separately.
5. Every partial assignment uses exactly its checked completion set. An ambiguous request cannot change the state without an explicit selected witness.
6. The compiler and runtime consume the producer's actual mathematical data. The independent checker rejects a changed original domain, missing coverage, invalid root path, lost free-coordinate witness, incorrect identity or inconsistent translated update.

**Proof.** Full projection and lifting yield a finite sign-invariant decomposition. Its exact roots and sectors partition each parent cylinder, including all lower-dimensional sections and nullifications. Induction establishes complete source coverage and the chart bijections in §3.1. Sign invariance proves the finite-abstraction transfer rule in §3.2. The root-order lemma in §4 proves the local graphical inference; the identity T=R+ME proves its transfer through an optional reduction. These results prove clauses 1–3, including algebraic counterexamples and witnesses from the finite exact decomposition.

Polynomial substitution constructs each edit obligation in the same source coordinates. The checked inverse identities for charts and overlays prove clause 4. Complete decomposition of each constant-assignment target set proves clause 5. For clause 6, the source specification is an independent checker argument; every constructed field used by the consumer is either checked by a polynomial identity or by the full root-stack/coverage induction. A later stage cannot justify a different domain by changing an embedded copy of the source. The runtime also takes a defensive copy of the checked program so that subsequent mutation of a caller's dictionaries cannot change its mathematics.

All rational/algebraic operations and finite CAD stages terminate under the stated arithmetic assumptions. Root selection and interpolation preserve real algebraicity for finite algebraic inputs. This establishes the executable restriction as well as the all-real semantic theorem. ∎

### 6.1 Trust boundary and falsifiability

`checker.py` imports no producer or compiler and does not call `ra_cad`, `decide`, or `sat`. It verifies the actual supplied projection levels, root unions, Sturm identities, isolators, complete alternating child lists, root ranks, sample-prefix equalities, sign tables, legal-leaf coverage, chart parameters, task conclusions and edit identities. A test disables the CAD constructor while checking a saved artifact.

Producer and checker share exact scalar/polynomial/Sturm/projection arithmetic in `exact.py`. This is an explicit trusted mathematical kernel, not a claim that a proof assistant has verified Python. The mathematical theorem rests on the stated arithmetic and projection lemmas. Tests supply execution and mutation evidence; they do not prove arbitrary-input correctness of the kernel.

Successful checker results are cached only by the full canonical JSON of the independent request and entire artifact. A changed mathematical field changes that exact key. Hashes bind saved artifacts but do not replace any mathematical check.

## 7. Required controls and examples

### 7.1 The loss-only quotient fails the edit

Use the original subject

$$y=(x-1)^2+2,\qquad0\le x\le2.$$

The executable example gives y the redundant bounding window [0,5], which does **not** assume the requested lower bound y≥2. The generated source-equation reduction is

$$y-2=(x^2-2x+1)+(y-x^2+2x-3).$$

The second summand is zero on the subject. The first has positive leading coefficient and exactly one real root, x=1, of multiplicity two. Its generated root diagram therefore proves y≥2 uniformly. This identity and root structure are outputs.

The settings 3/4 and 5/4 both have loss 33/16. The declared update x↦x+1/4, with y recomputed from the same model, gives:

| Original x | Original y | Updated x | Updated y |
|---:|---:|---:|---:|
| 3/4 | 33/16 | 1 | 2 |
| 5/4 | 33/16 | 3/2 | 9/4 |

Hence loss alone is adequate to report loss and inadequate to implement this edit. Minimizing the displayed scalar count before checking the composed task/edit promise gives the wrong verdict. `results/loss_quotient_obstruction.json` records both exact runs and their commuting full-state readings.

The generated reverse/double view is t=−2x. Its exact window is [−4,0], its decoder is x=−t/2, and its translated edit is t↦t−1/2. Reusing [0,2] or adding +1/4 in t coordinates would implement different mathematics. The stored view, compiled polynomial and tests check these values.

Changing the claim to y>2 returns `DISPROVED` with the exact counterexample (1,2). A local proof over the other cells cannot remove that exceptional point from the source.

### 7.2 Algebraic branches without a supplied parametrization

The circle input is just

$$x^2+y^2=1,\qquad(x,y)\in[-2,2]^2,$$

the task 1−x²≥0 and the rotation edit (x,y)↦(−y,x). No rational parametrization or branch chart is supplied. The procedure generates eight legal charts, including algebraic root sections and zero-dimensional boundary/axis states. On the noncritical base intervals the relevant root selectors are the two branches of a quadratic; they are stored as exact ordered roots, not numerical square-root approximations.

The run starts at (3/5,4/5), applies the rotation and reads (−4/5,3/5). Both semantic paths agree. This is beyond a single polynomial decoder and includes generated branch domains and exceptional points.

### 7.3 A legal edit changes the current proof conditions

The second branching subject is

$$y^2=(x^2-1)^2,\qquad x\in[-2,2],\ y\in[-3,3].$$

The uniform task is

$$H:y\ge0\quad\Rightarrow\quad P:y\ge x^2-1.$$

This implication is true: write a=x²−1. On the source y=±a; y≥0 forces y=|a|≥a. The executable proof instead checks the full generated sign atlas, producing 24 legal charts including the intersections at (±1,0).

The legal edit (x,y)↦(x,−y) sends (2,3) to (2,−3). The subject equation remains true. H changes from true to false and P changes from true to false. The uniform theorem remains `PROVED`. The target chart and its root evidence are selected anew. This distinguishes a theorem under hypotheses from a verdict about the current state.

### 7.4 The consumer demonstrably reads the producer's output

One test changes a valid producer affine view to z_x=3x+5 with image window [5,11], without changing the source. The checker accepts that semantically valid view. The compiler then produces a different translated edit. The runtime displays 29/4 before the increment and 8 afterward. A consumer hard-coded to the default normalization could not pass this test.

Exact-state regression also initializes (x,y)=(√2,√5), applies a coordinate swap and verifies both commutation and the changed current claim. It exercises root selection across several algebraic extensions. Returned observations are detached from the checked session data; modifying a fibre count or candidate descriptor cannot alter a subsequent result.

Other tests remove a legal chart, corrupt a root isolator, change a source window, drop a source-coordinate witness, alter a reduction identity, or change a translated update. They are rejected. These tests act on mathematical fields; a shared identifier is not sufficient for acceptance.

## 8. Independent trial and its exact result

A separately prompted AI agent acted as a second author. It selected and froze a subject/task before seeing the compiler design, and derived its oracle before consulting the implementation. This is an independent task-selection/checking exercise, **not** an external human trial or a usability study.

The frozen source file's SHA-256 is:

`0db4cb989b52f482f2fee2f51cbbed401d3d1ea3d18c4a86e1d32a40e86277e1`

The subject is the stipulated dimensionless scalar reactor equation

$$\dot c=q+6c^2-11c-c^3,$$

with equilibrium states satisfying its right-hand side equal to zero and windows 0≤c≤4, 0≤q≤12. The supplied stability classifier calls an equilibrium attracting when

$$11-12c+3c^2>0,$$

repelling when it is negative, and linearly inconclusive when it is zero. The task asks for the equilibria at q=6 and the exact feed-rate interval admitting two attracting equilibria, including endpoint behavior. No chart, auxiliary construction, discriminant, figure or repair rule was supplied.

### 8.1 Generated outputs

The procedure generates 23 legal charts and a complete parameter partition. The exact counting output gives:

| Feed q | Distinct equilibria | Attracting | Repelling | Zero linear test |
|---|---:|---:|---:|---:|
| 0 | 1 | 1 | 0 | 0 |
| 11/2 | 1 | 1 | 0 | 0 |
| 6 | 3 | 2 | 1 | 0 |
| 25/4 | 3 | 2 | 1 | 0 |
| 13/2 | 1 | 1 | 0 | 0 |
| 12 | 1 | 1 | 0 | 0 |
| Either threshold below | 2 | 1 | 0 | 1 |

At q=6, the concentrations are exactly 1, 2 and 3. The program's generated projection family includes

$$q^2-12q+\frac{968}{27}.$$

`region.py` searches generated projection sign atoms and verifies equivalence on every certified parameter cell. It extracts the condition

$$27q^2-324q+968<0,$$

and checks the completed-square identity

$$27q^2-324q+968=27(q-6)^2-4.$$

Thus the actual output, not just the independent oracle, specifies

$$\boxed{27(q-6)^2<4}$$

or equivalently

$$\boxed{6-\frac{2\sqrt3}{9}<q<6+\frac{2\sqrt3}{9}}.$$

Both endpoints are excluded. The interval endpoints are stored as exact root descriptors with rational isolators, and its open/closed flags are derived from the selected CAD cells. `results/reactor.region.json` preserves the polynomial, positive normalization multiplier, interval endpoints and checked completed-square data.

### 8.2 Independent derivation and nonlinear endpoint stability

Write u=c−2 and a=q−6. The equilibrium equation becomes

$$u^3-u=a,$$

and the linear stability classifier is 3u²−1. Its zeros are u=±1/√3. The corresponding feed values are 6∓2/(3√3). On the three intervals separated by those critical concentrations, the cubic has respectively positive, negative and positive derivative. Its local maximum and minimum therefore delimit exactly the interval with three distinct equilibrium concentrations. All three lie in the supplied window in the coexistence interval. Outside it there is one admitted equilibrium, including the supplied feed-window endpoints. These statements are also independently checked by the complete root counts.

At a threshold let α be the double equilibrium and β the remaining simple equilibrium. The exact flow factorization is

$$\dot c=-(c-\alpha)^2(c-\beta),\qquad\beta=6-2\alpha.$$

At the lower feed threshold, α=2+1/√3 and β=2−2/√3. Near α the flow is negative on both sides: it attracts from larger concentrations and repels from smaller ones. At the upper threshold, α=2−1/√3 and β=2+2/√3. Near α the flow is positive on both sides: it attracts from smaller concentrations and repels from larger ones. Each double equilibrium is consequently semistable, not two-sided attracting. This refines the stipulated zero linear-test classification; it does not relabel that classifier as a solver failure.

### 8.3 All seven edit outcomes

Each request starts from (c,q)=(1,6).

| Assignment | Exact outcome |
|---|---|
| q=25/4 | Three completions; `AMBIGUOUS`; current state unchanged until a witness is chosen. |
| q=13/2 | One completion; applied, attracting. |
| c=2 | Unique completion (2,6); applied, repelling. |
| q=0 | Unique completion (0,0); boundary admitted. |
| c=4 | Unique completion (4,12); boundary admitted. |
| q=−1 | No completion in the source window; rejected without a state change. |
| c=1 and q=25/4 | No equilibrium completion; rejected without a state change. |

The trial required one manual semantic clarification: an unassigned target coordinate is unconstrained by the initial state and must be solved from the source, rather than silently retained. The original frozen JSON was not modified. `trial/edit-semantics-addendum.md` records this intervention. The generator supplied no alternative repair policy.

The initial attempt was unsuccessful within the observed execution period: the inherited producer used a large root-union polynomial to describe roots already definable by linear or quadratic polynomials. Its algebraic lifting was interrupted. The generic remedy selects a lowest-degree specialized polynomial with exactly one root in the **same complete-union isolator**. The independent checker still verifies the complete root union, root rank and coverage. This change was made after the trial exposed the performance issue and is disclosed as such; it is not a subject-specific cubic handler.

The independent regression suite then passed all ten of its tests, including exact endpoint multiplicities, whole-parameter-set equality, all edit outcomes and explicit witness transport. A test-only comparison error from deserializing two algebraic values into unrelated ordered fields was also corrected and its unsuccessful log retained. Full trial inputs, outputs, manual choices and execution records are included.

This trial supports transfer to a separately selected task. It does not establish learner comprehension, ease of use, or a rate of success across an independently sampled population of subjects.

## 9. Comparison with the requested baselines

All repository comparisons below refer to the requested commit `720a021`. Pending submission status is not treated as acceptance.

| Baseline | Its supplied choices and actual outputs | Difference established here |
|---|---|---|
| Q112 finite composition [3] | Finite source tables and rational raw grids; supplied media, decoders, embedding/chart/retraction/enrichment/cue alternatives. Exhaustive joint enumeration, Horn proof data, readers, repairs and frontiers. | This procedure derives continuous root charts and their decoding functions from polynomial subject/task data before compiling interactions. It does not claim that finite enumeration was incomplete in its declared language. |
| Q110 continuous construction [4] | Genuine generated encode/decode maps and conic atlases for ten algebraic production families; scoped obstructions and declared law/operation checks. | Uses one generic exact root-coordinate construction rather than restricting successful chart generation to those named families, and binds proof inference and edits to the produced atlas. |
| Q111 continuous readers [5] | Generates coordinate/feature subsets and shears; supplied feature/shear/sensor profiles; bounded-degree polynomial readers and relative frontiers. | Uses algebraic root selectors and explicit branch witnesses; it does not assume one polynomial decoder or optimize a reader without checking its edit promise. |
| Q115/Q116 construction submissions [6,7] | Q115 has one-parameter rational constructor and guard grammars. Q116 generates several proof/repair constructions, but its curve interface supplies a rational parametrization and its convex-repair interface supplies a strict center. | No parametrization, center or repair rule is supplied here. The generated legal cells include branches, critical sections and source boundaries; unsupported topological/global-retraction questions are not claimed solved. |
| Grammar-relative carrier discovery [8] | Genuine structural generation from finite algebra tables for declared algebraic families. | Credits that discovery; this result concerns real polynomial source states and a different exact chart/inference/interaction contract. |
| Claim-driven guarded proof search [9] | Generates typed geometric proof DAGs and guarded covers from supplied seed/constructor/options/guard languages, and already uses exact CAD for real-domain verification. | Reuses its arithmetic substrate with attribution. The added construction generates root-coordinate charts and their evidence, then consumes those actual charts in an interaction. |

This is a compositional construction in a disclosed effective language. It is not a claim to have invented CAD, solved optimal geometric explanation, or turned arbitrary continuous-map search into a first-order decision problem.

## 10. Replay, verification and requirement closure

The complete replay commands are in `README.md`; each saved program can be checked against its independently supplied original request with `checker.py`. `run_examples.py` reconstructs every delivered example artifact and SVG.

| Q117 requirement | Delivered resolution |
|---|---|
| Source/display semantics and translations | Exact root-relative charts, full state witnesses, affine maps, original-window/unit binding; §§3,5 and `SCHEMA.md`. |
| Derived visible inference | Generated root-parity evidence, optional checked equality reductions, complete legal-chart sign table; §4 and actual SVGs. |
| Invalid claims | Exact legal counterexample, including strict parabola bound at (1,2); no fabricated proof. |
| Runnable declared edits | Separate compiler and JSON-line interaction, exact partial domains, state/hypothesis/chart changes and commutation records; §5. |
| One theorem and counterexamples to local composition | §6 plus loss-only obstruction, reversed-window control and semantic mutation tests. |
| Actual producer-output consumption | Runtime root evaluation from produced polynomial lists and paths; changed-valid-view test and inconsistent-artifact rejection. |
| Transfer beyond development examples | Generated circle branches, genuine proof-changing edit, frozen independent reactor input/oracle and disclosed interventions. |
| Effective scope and exhaustion | §1, §2, `SCHEMA.md`; full construction under exact arithmetic, no nonexistence claim from interrupted work. |

`results/validation.json` and the adjacent test logs record the final execution evidence: **70 tests passed, all eight examples rebuilt, and the separate producer, compiler, checker and two command-line interaction replays passed.** The reactor replay explicitly returned `AMBIGUOUS` before applying a selected completion. The theorem and proofs establish the general mathematical claim under their explicit kernel assumptions. Tests establish the stated observed implementation behavior. Human usability is not conflated with either.

## References

[1] Dennis S. Arnon, George E. Collins and Scot McCallum, *Cylindrical Algebraic Decomposition I: The Basic Algorithm*, Purdue TR 82-427; subsequently *SIAM Journal on Computing* 13(4), 865–877. [Institutional record](https://docs.lib.purdue.edu/cstech/351/); [accessible report](https://www.lacl.fr/~pvanier/cours/2015-2016/lm/articles/Cylindrical%20Algebraic%20Decomposition%20I-%20The%20Basic%20Algorithm.pdf); [DOI](https://doi.org/10.1137/0213054). Theorems 3.1 and 3.9 and Corollary 3.10 are the cited root-section and full-projection results.

[2] Saugata Basu, *Algorithms in Real Algebraic Geometry: A Survey*, §§2.1–2.1.2. [Author's text](https://www.math.purdue.edu/~sbasu/raag_survey2011_final.pdf).

[3] [Q112-resolution.zip at 720a021](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/docs/research/responses/pending/Q112-resolution.zip), particularly `q112/SCHEMA.md`, `engine.py` and `checker.py`.

[4] [Q110-continuous-carrier-discovery.zip at 720a021](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/docs/research/responses/pending/Q110-continuous-carrier-discovery.zip), particularly `q110/SCHEMA.md` and `engine.py`.

[5] [Q111-resolution.zip at 720a021](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/docs/research/responses/pending/Q111-resolution.zip), particularly `Q111-resolution/SCHEMA.md`.

[6] [Q115-resolution.zip at 720a021](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/docs/research/responses/pending/Q115-resolution.zip), particularly `q115/SCHEMA.md`.

[7] [Q116-resolution.zip at 720a021](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/docs/research/responses/pending/Q116-resolution.zip), particularly `q116/SCHEMA.md`, `engine.py` and its explicit curve-parameterization requirement.

[8] [Algebraic carrier discovery at 720a021](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/720a021/tools/engines/algebraic_carrier_discovery), `README.md`, `SCHEMA.md`, `PROOFS.md` and engine/checker source.

[9] [Guarded 3D proofs at 720a021](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/720a021/tools/engines/guarded_3d_proofs), particularly `SCHEMA.md` and the reused [exact.py](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/tools/engines/guarded_3d_proofs/exact.py). `PROVENANCE.md` records local hashes and the compact-root adaptation.
