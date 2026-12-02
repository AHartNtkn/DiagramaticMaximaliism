# Q99 exact certificate schema, version 1

## 1. Contract and scope

This document specifies the data accepted by [checker.py](checker.py) and the candidate specifications consumed by [engine.py](engine.py). The checker uses exact rational arithmetic and a fixed polynomial proof language. It does not execute supplied code, import supplied modules, invoke an external decision oracle, or dispatch on a subject-domain name. The descriptive name has no mathematical role.

The four substantive verdict strings are:

- CERTIFIED_FREE_THEOREM
- REJECTED_POST_HOC_PLOT
- REJECTED_INCOMPLETE_STRATA
- REJECTED_INSUFFICIENT_SUBSTRATE

They classify successfully checked certificates under this policy. They do not classify every possible mathematical input. Invalid evidence produces INVALID_CERTIFICATE. The bounded search engine reports INCONCLUSIVE when it cannot produce an accepted certificate, including when the supplied specification is invalid.

CERTIFIED_FREE_THEOREM means admissible construction syntax plus checked universal conclusions, together with the support and profile evidence required below. It does not mean that the checker recovered the historical origin of constants or proved that geometry made an indispensable contribution. In particular, the observation check named has_geometry establishes only syntactic participation of a geometric measurement. A measurement may cancel algebraically. Empty ambient support is permitted.

The real fragment uses affine coordinates, a symmetric two-dimensional bilinear form, rational polynomial identities and cone certificates, and a finite partition of a product of closed intervals or unbounded intervals. The integer fragment uses a specific disjoint-union induction rule for half-open integer rectangles. Neither fragment implements a general semialgebraic decision procedure or unrestricted geometric induction. The general theorems and limitations are explained in [PROOFS.md](PROOFS.md).

## 2. Files, envelopes, and command-line behavior

### 2.1 Engine input

The engine reads a single **bare specification**: the record defined in section 4. It attempts proof and countermodel search and writes a complete certificate envelope only after calling the checker on the proposed envelope.

From this directory:

~~~sh
python3 -I engine.py probes/midpoint.json -o midpoint-certificate.json
python3 -I checker.py midpoint-certificate.json
~~~

The engine requires one input path and the output argument -o or --output. On success it writes the envelope to the output path, prints the accepted checker result as one JSON line, and exits with status 0. Caught search, validation, arithmetic-budget, parsing, or file errors produce a JSON record with status INCONCLUSIVE and a reason, and exit status 2. A search failure does not establish falsehood, missing ambient strength, or a minimum support.

The engine is not standalone: it loads the adjacent checker.py as its executable dependency. Candidate specifications remain data. The checker itself has no sibling imports.

### 2.2 Checker input

The checker reads an **envelope** with exactly these fields:

| Field | Value |
|---|---|
| version | JSON integer 1 |
| spec | A complete specification |
| verdict | One of the four substantive strings above |
| evidence | The verdict-specific record defined below |

The checker accepts zero or more positional certificate paths. With no paths, it reads one envelope from standard input. For each input it prints one JSON result. A successfully verified envelope has status ACCEPTED_CERTIFICATE, its verdict, the specification name, and the relevant computed details. A malformed or unsupported envelope, or failed proof obligation, has status INVALID_CERTIFICATE and a reason. The process exits with status 1 if any input fails and 0 otherwise.

~~~sh
python3 -I checker.py first-certificate.json second-certificate.json
python3 -I checker.py < first-certificate.json
python3 -I checker.py --freeze FREEZE.json first-certificate.json
~~~

The optional --freeze argument checks the manifest before processing certificates. A freeze failure prints INVALID_CERTIFICATE and exits with status 1. Standard command-line argument errors are handled by Python's argument parser.

## 3. JSON, names, and exact numbers

Duplicate JSON keys are forbidden at every record level. JSON floating-point literals, exponent-form numeric literals, NaN, and Infinity are forbidden. Integers are permitted only where a field explicitly requires a JSON integer, such as a version, index, sign, exponent, mask, or natural-number bound. Booleans do not count as integers.

A **rational** is a JSON string matching:

~~~text
-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?
~~~

Its length is at most 512 characters. Examples are "0", "-3", "7/5", and "-12/7". A leading plus sign, decimal point, whitespace, denominator sign, zero denominator, or leading zero in a multi-digit integer is rejected. "-0" and unreduced fractions such as "2/4" are accepted; arithmetic and emitted values are normalized exactly. Numerical coordinates must therefore be written as strings, not JSON numeric literals.

An **identifier** matches:

~~~text
[A-Za-z][A-Za-z0-9_]{0,63}
~~~

Layout and parameter identifiers are distinct across their combined list. Point identifiers are distinct within the construction; axiom identifiers are distinct within the axiom list. Observation names are record keys and must also be identifiers. The point, scalar-variable, observation, and axiom namespaces are otherwise separate.

The internal scalar variable $answer is reserved. It cannot be declared as an identifier or supplied as a scalar-expression leaf. Its role in diagnostic displays and packed proof polynomials is specified below.

The parser limits the decoded input text to 8,000,000 characters and JSON nesting depth to 80. Records described with an exact field list reject additional fields. Null is allowed only for the unbounded real interval endpoints described below.

## 4. Complete specification record

Every specification has the following required fields:

| Field | Meaning |
|---|---|
| version | JSON integer 1 |
| name | Descriptive string of at most 300 characters |
| family | Real-family or integer-family record |
| layout | Ordered list of layout-variable identifiers |
| gram | Three scalar expressions defining the symmetric bilinear form |
| axioms | Ordered list of nominated optional ambient constraints |
| construction | Ordered point-construction records |
| observations | Nonempty record mapping names to observation expressions |
| claim | Nonempty ordered list of target comparisons |
| profile | Ordered list of distinct observation names |
| cover | Complete-domain, selected-cell, induction, or prefix declaration |

The only optional top-level fields are **display** and **induction**. Their permitted combinations are restricted below. A native real specification has neither. A diagnostic real display uses display. Every integer specification uses induction and forbids display and diagnostic answer constructors.

At least one constructed point and one claim are required. The profile must include every observation named by a claim, and may include additional observations. A real specification forbids induction.

## 5. Parameter families and canonical cells

### 5.1 Real family

The family record has exactly the fields kind and parameters. kind is "real". parameters is an ordered list of one to three records, each with exactly:

| Field | Meaning |
|---|---|
| name | Parameter identifier |
| lower | Rational lower endpoint, or null for negative infinity |
| upper | Rational upper endpoint, or null for positive infinity |
| cuts | List of at most eight rational cuts |

Finite endpoints are included in the domain. When both endpoints are finite, lower must be no larger than upper. Every cut must lie in the declared interval. Input cuts may be unordered or repeated: the checker sorts their distinct rational values.

The parameter domain is the Cartesian product of these intervals. A parameter with equal finite endpoints contributes a singleton factor.

For each axis the checker adds every finite endpoint to the cut set, sorts it, and constructs the following disjoint sequence from left to right:

1. An initial open unbounded interval if the lower endpoint is null.
2. A singleton at each cut.
3. The open interval between every pair of consecutive cuts.
4. A final open unbounded interval if the upper endpoint is null.

With no cuts and both endpoints null, the axis has the single cell \(\mathbb R\). Empty open intervals are not created because cuts are distinct.

The canonical parameter cells are the Cartesian products of these axis cells. Their indices start at zero in lexicographic order of axis indices, with the last axis changing fastest. There are at most 512 cells. Every parameter has exactly one cell, including every finite endpoint and every intersection of cut faces.

For one parameter t with domain \(\mathbb R\) and cut "0", the indices are:

| Cell index | Parameter set |
|---|---|
| 0 | \(t<0\) |
| 1 | \(t=0\) |
| 2 | \(t>0\) |

For t with lower "0", upper null, and cut "0", cell 0 is \(t=0\), and cell 1 is \(t>0\).

The real cover field is either the string "all" or a nonempty list of distinct valid canonical indices. The checker sorts an index list. A list selecting every index is equivalent to "all". A selected subset is a declaration of the cells claimed to have valid proofs; it cannot certify a universal theorem while omitting cells.

### 5.2 Canonical representative and assumptions

The representative of a singleton is its cut. For an open interval it is:

- The midpoint when both bounds are finite.
- One less than the finite upper bound when the lower bound is infinite.
- One greater than the finite lower bound when the upper bound is infinite.
- Zero when both bounds are infinite.

Representatives of product cells are the corresponding parameter tuples. They are rational and legal, but evaluating a representative does not replace the universal proof for its cell.

Each cell supplies exact polynomial assumptions. For a parameter named t:

| Cell constraint | Assumption key | Polynomial and relation |
|---|---|---|
| Singleton \(t=a\) | cell:t:eq | \(t-a=0\) |
| Finite lower open bound \(t>a\) | cell:t:lo | \(t-a>0\) |
| Finite upper open bound \(t<b\) | cell:t:hi | \(b-t>0\) |

Infinite bounds supply no assumption. Replace t with the actual parameter name in the key.

### 5.3 Integer family

The family record has exactly kind, variable, and start. kind is "integer"; variable is the natural-parameter identifier; start is a JSON integer between 0 and 10,000. The domain is every integer \(n\ge\mathrm{start}\).

Integer specifications require empty layout and axioms lists. Their cover is either "induction" or a record with the sole field prefix_through. The latter is a JSON integer between start and start + 200, inclusive.

The assumption available to integer order proofs has key integer:lower, polynomial \(n-\mathrm{start}\), and relation ge. A cone certificate using that assumption proves its result for every real \(n\ge\mathrm{start}\), which suffices for the integer domain.

## 6. Scalar expressions and construction-coordinate expressions

An expression is a rational string, a declared scalar-variable name, or an array with an operation name followed by its operands. In the following productions e, e1, and e2 denote recursively valid expressions. They are grammar metavariables, not literal input strings.

| AST form | Meaning | Available modes |
|---|---|---|
| Rational string | Exact constant | All |
| Parameter name | Declared parameter | All |
| Layout-variable name | Declared layout scalar | Scalar and observation only |
| ["+", e1, e2] | \(e_1+e_2\) | All |
| ["-", e1, e2] | \(e_1-e_2\) | All |
| ["scale", q, e] | \(q e\), with q a rational string | All |
| ["*", e1, e2] | \(e_1e_2\) | Scalar and observation only |
| ["pow", e, k] | \(e^k\), with JSON integer \(0\le k\le16\) | Scalar and observation only |

There is no implicit n-ary addition, unary-minus array, expression-valued scale coefficient, division node, square root, arbitrary function call, conditional, or executable callback. Negation can be written using scale with coefficient "-1". Expression nesting is limited to 40.

Scalar expressions are used for Gram entries, optional axioms, claim right-hand sides, display source expressions, integer closed forms, and integer increments. They do not refer to constructed points or observation names.

Native point-coordinate expressions use only rational strings, parameters, addition, subtraction, and rational scaling. They cannot read layout variables and cannot perform multiplication or exponentiation. Their expanded coordinates are therefore rational affine expressions in the subject parameters. Diagnostic answer constructors are the explicit exception described in section 13; their use prevents a native certificate.

## 7. Point construction

Construction is an ordered list of at most 64 records. Every referenced point must have been constructed earlier. Each record has an identifier id and exactly one of these formats:

### 7.1 Coordinate point

Fields: id, op, xy. op is "point"; xy is a two-element array of coordinate expressions. It declares the point with those two affine coordinates.

### 7.2 Affine combination

Fields: id, op, terms. op is "mix"; terms is a nonempty list of at most 32 two-element arrays. Each term is a rational-string weight followed by an earlier point identifier. The sum of the weights must equal one exactly.

The resulting point is the weighted affine combination. Weights may be negative; this operation is not restricted to convex combinations.

### 7.3 Translation

Fields: id, op, point, from, to. op is "translate"; the last three fields reference earlier points. The result is

\[
\mathrm{point}+\mathrm{to}-\mathrm{from}.
\]

Unknown construction operations, forward references, self references, repeated point identifiers, and nonlinear native coordinate expressions are invalid.

## 8. Observations, claims, and profiles

Observation expressions permit all scalar-expression operations from section 6 and the following geometric measurements:

| AST form | Exact meaning |
|---|---|
| ["coord", P, i] | Coordinate i of point P; i is JSON integer 0 or 1 |
| ["q", P, Q] | The declared bilinear quadrance of \(Q-P\) |
| ["orient", P, Q, R] | \(\det(Q-P,R-P)\), the signed double area |
| ["area", P, Q] | \((Q_x-P_x)(Q_y-P_y)\) |

P, Q, and R in this table denote point identifiers. Every observation expression must syntactically refer to at least one of these measurements. The syntax test does not establish that the measurement survives polynomial simplification, that a nonempty ambient support is necessary, or that the observation is invariant under arbitrary changes of coordinate frame.

The area observation is a signed coordinate product. It does not by itself assert that P is a lower corner, Q is an upper corner, or the endpoints are integral. The integer partition rule separately verifies those conditions where required.

A claim record has required fields expr and relation and optional rhs:

- expr names a declared observation.
- relation is "eq", "ge", or "gt".
- rhs is a scalar expression; its default is "0".

If the observation is \(O\) and the right side is \(R\), the checked residual is \(O-R\). The relations respectively require that residual to equal zero, be nonnegative, or be positive. The universal target is the conjunction of all claim records, in their listed order. A right-hand side cannot reference an observation by name; a difference of measurements can instead be declared as a new observation.

The profile is a list of distinct observation names. Every claimed observation must appear. Its signature at a parameter is the ordered tuple of signs of the **raw observation polynomials**, not of the claim residuals. A positive right-hand side therefore does not change the definition of the profile.

## 9. Ambient interpretation, layout variables, and optional support

The fixed background interpretation is the real affine plane with standard real arithmetic, the declared coordinate frame, and the construction and measurement definitions above.

The gram list has exactly three scalar expressions:

\[
[g_{00},g_{01},g_{11}],\qquad
G=\begin{pmatrix}g_{00}&g_{01}\\g_{01}&g_{11}\end{pmatrix}.
\]

After exact polynomial expansion, every entry must have degree at most one and use layout variables only. Constants are permitted. For a displacement \((x,y)\), the q observation evaluates

\[
g_{00}x^2+2g_{01}xy+g_{11}y^2.
\]

The Gram record does **not** automatically assert positive definiteness, positive semidefiniteness, orthogonality, unit axes, or Euclidean distance. An indefinite symmetric form is legal unless the declared constraints exclude it. The term quadrance here denotes the displayed quadratic expression.

There are at most four layout variables and at most six nominated optional axioms. Each axiom record has exactly id, expr, and relation. Its expression must expand to an affine polynomial in layout variables only. The relation is eq, ge, or gt against zero.

For an axiom with identifier a, the proof-assumption key is axiom:a. The list order assigns the bit positions used by support masks: axiom zero has bit \(2^0\), axiom one has bit \(2^1\), and so on. With m axioms, the full mask is \(2^m-1\).

A native real theorem has the precise meaning

\[
\forall\theta\in\Theta\ \forall\lambda\in\mathbb R^{|\mathrm{layout}|},
\quad A_{\mathrm{full}}(\lambda)
\Rightarrow
\bigwedge_k C_k(\lambda,\theta)\mathrel{\bowtie_k}0.
\]

The construction coordinates depend on \(\theta\), not on \(\lambda\). The observations and claim right sides can depend on \(\lambda\) through the permitted scalar and measurement syntax. “Every legal layout” in this implementation means every assignment to these declared layout variables satisfying the retained constraints. It does not quantify over arbitrary independently positioned point drawings.

The fixed background is never removed during support minimization. Optional support measures only the nominated finite axiom list, relative to that background, parameter domain, construction, and conjunction of claim residuals. In particular, polynomial arithmetic, coordinate definitions, and the measurement interpretations are not counted as optional axioms.

## 10. Packed polynomial format

Proof evidence uses expanded sparse polynomials rather than expression ASTs. The variable order is fixed:

1. Layout variables in specification order.
2. Parameter variables in family order.
3. The reserved variable $answer.

The final variable is present in the polynomial ring even for a native specification. With no layout variables and one parameter t, the exponent-vector order is \([t,\$answer]\).

A packed polynomial is an array of terms. Each term is a two-element array consisting of a nonzero rational-string coefficient and its exponent vector. The exponent vector has exactly one JSON integer per ring variable, each between 0 and 32. Terms are sorted in strictly increasing lexicographic order of exponent vectors. Duplicate exponent vectors and zero coefficients are invalid.

For ring order \([t,\$answer]\), these complete examples denote zero, one, and \(3t^2-2\), respectively:

~~~json
[]
~~~

~~~json
[["1", [0, 0]]]
~~~

~~~json
[["-2", [0, 0]], ["3", [2, 0]]]
~~~

The term order and omitted zero coefficients are canonical. Input rational coefficients need not be reduced. The checker normalizes them exactly.

Expanded polynomials are limited to 4,096 monomials and total degree 32. Intermediate coefficient numerator and denominator bit lengths are limited to 8,192. A multiplication with more than 1,000,000 input monomial pairs is rejected. These are kernel resource bounds, not claims that every bounded-degree true polynomial statement has a certificate.

## 11. Equality and inequality cone certificates

A proof record has exactly the fields equalities and terms.

Each equality entry has exactly:

| Field | Meaning |
|---|---|
| assumption | Key of an available eq assumption |
| multiplier | Arbitrary packed polynomial |

Each cone term has exactly:

| Field | Meaning |
|---|---|
| coefficient | Strictly positive rational string |
| square | Packed polynomial to be squared |
| factors | List of keys of available ge or gt assumptions |

Keys refer to the current cell assumptions, retained optional axioms, or integer:lower. A removed axiom, absent bound, or equality used as an inequality factor is invalid. Factor lists may repeat keys. They may also be empty.

If \(E_a=0\) are equality assumptions and \(G_j\ge0\) or \(G_j>0\) are inequality assumptions, the checker verifies the exact polynomial identity

\[
T=
\sum_a M_aE_a+
\sum_i c_iS_i^2\prod_{j\in J_i}G_j.
\]

It expands both sides and compares their exact coefficient dictionaries. It does not accept agreement at sample points as a polynomial identity.

For an eq target, the terms list must be empty. For a ge target, every displayed cone term is nonnegative on the assumptions, and equality terms vanish.

For a gt target, at least one term must be recognized as strictly positive. The implemented sufficient criterion is exact:

- Its square polynomial is a nonzero constant.
- Every listed factor has relation gt.
- Its coefficient is strictly positive, as required for every cone term.

An empty factor list qualifies when the square is a nonzero constant. A nonconstant square is not recognized as strictly positive merely because it is nonzero as a formal polynomial. For example, strict positivity of a square on an open cell can instead be expressed with repeated strictly positive cell factors when the resulting identity is exact.

There are at most 256 equality entries, 4,096 cone terms, and 64 factors per cone term. The zero identity has the complete proof record {"equalities": [], "terms": []}.

## 12. Real-family certificate evidence

### 12.1 Common assignments and cell-proof lists

A layout witness is a record with exactly the declared layout-variable names as keys, each mapped to a rational string. With no layout variables it is {}. It must satisfy every nominated ambient constraint. Constraints are parameter-independent, so this one assignment establishes nonvacuity throughout the parameter domain.

A full values record has exactly all declared layout and parameter names, with rational-string values. It omits $answer. Countermodels must lie in the parameter domain and satisfy every retained optional axiom. At least one target residual must violate its specified comparison.

A cell-proof list has one record for every required cell and no others. Each record has exactly cell and proofs. cell is the canonical JSON integer index; proofs lists one cone certificate for each claim, in claim order. Entries need not be sorted, but repeated indices are rejected.

### 12.2 CERTIFIED_FREE_THEOREM

The cover must select every canonical cell. Evidence has exactly layout, subsets, and profiles.

**layout** is the full-theory layout witness above.

**subsets** classifies every optional-axiom subset. Its length is exactly \(2^m\), and every mask from zero through \(2^m-1\) appears once. Each item has one of two exact formats:

| kind | Required fields | Obligation |
|---|---|---|
| "proof" | mask, kind, cells | A cell-proof list for every canonical cell using only that mask's axioms |
| "model" | mask, kind, values | A rational countermodel satisfying that mask and falsifying the target |

The full mask must have kind "proof". No subset may remain unclassified. Because every subset has a proof or an actual countermodel, accepted support minima are semantic minima among the nominated subsets, not merely minima among proofs found by the search engine.

The checker reports every inclusion-minimal proving subset, the smallest cardinality among proving subsets, and every support attaining that cardinality. Dropping an axiom from an inclusion-minimal support leaves a subset classified by a countermodel. This minimality concerns the universal conjunction of claim residuals, not the profile invariance proofs and not the fixed background.

**profiles** has exactly one record for every canonical cell. Each record has exactly cell, signs, and proofs:

- cell is the canonical index.
- signs lists JSON integers from \(\{-1,0,1\}\), in profile order.
- proofs lists a cone certificate for each profile observation, in that same order.

For sign zero, the target is the observation polynomial with relation eq. For sign one, the target is the observation polynomial with relation gt. For sign minus one, the target is the negated observation polynomial with relation gt. Each proof uses the full axiom mask and the current cell.

The checker also evaluates the observation at the cell's canonical parameter representative and the supplied layout witness and checks the declared sign. The cone proof establishes invariance across the entire cell and every legal layout; the evaluation is an additional consistency check.

### 12.3 REJECTED_INSUFFICIENT_SUBSTRATE

The cover must select every canonical cell, and the construction must be native. Evidence has the sole field values, a full assignment satisfying every optional axiom and falsifying at least one target comparison.

The reported model is the real affine plane with its standard affine operations, the Gram entries evaluated at this assignment, and the supplied parameter tuple. It refutes entailment from the exact declared substrate and background. It does not identify a uniquely necessary strengthening.

The diagnostic is unavailable for an incomplete cover: coverage failure takes priority in this contract.

### 12.4 REJECTED_INCOMPLETE_STRATA

The cover must select a proper nonempty subset of canonical cells, and the construction must be native. Evidence has exactly layout, covered, and values:

- layout is a satisfying assignment for the full optional-axiom list.
- covered is a cell-proof list for exactly the selected cells, using the full mask.
- values is a full-theory countermodel whose parameter lies in an omitted cell.

Thus the selected cells are universally valid and the emitted omitted parameter actually falsifies the target. An incomplete cover of a universally true claim does not have a certificate of this form; the engine may report INCONCLUSIVE. This verdict is stronger than merely finding an uncovered parameter.

## 13. Sound diagnostic answer displays

The following additional ASTs are permitted only in coordinate-expression mode and only for diagnosing an answer-dependent construction:

| AST form | Interpreted coordinate |
|---|---|
| ["answer_sign", source] | The sign \(s\in\{-1,0,1\}\) of the scalar source expression |
| ["lookup_sign", source, [a, b, c]] | a, b, or c for source sign -1, 0, or 1 |

The three lookup values are rational strings. The source is a scalar expression and may be nonlinear. The constructor compiles every answer-valued leaf using the internal variable $answer. A lookup compiles to the exact polynomial

\[
b+\frac{c-a}{2}s+
\left(\frac{a+c}{2}-b\right)s^2,
\]

which has the requested three values at \(s=-1,0,1\).

Every real specification with these leaves must provide a display contract to receive the diagnostic verdict. The contract has exactly source and relation. source is a scalar expression, and relation is eq, ge, or gt against zero.

For REJECTED_POST_HOC_PLOT, evidence is exactly {}. The checker requires:

1. A real family with at least one diagnostic leaf and a display contract.
2. Every diagnostic leaf's source polynomial equals the display source polynomial exactly.
3. Exactly one claim comparison.
4. The expanded claim residual depends only on $answer.
5. For each of \(s=-1,0,1\), the displayed claim comparison has the same truth value as the display relation applied to s.

The last condition proves that the plotted comparison faithfully displays the source comparison for every possible source sign. It does not prove that the source comparison is universally true. The result reports the number of diagnostic leaves and the complete three-sign equivalence table.

Native certification and native counterprobe verdicts reject any diagnostic leaf, even if its contribution later cancels. A display contract without a diagnostic leaf is invalid. Unknown oracle-like operations are invalid syntax rather than automatically accepted post-hoc diagnoses.

This policy detects explicitly declared answer dependence and its propagation through affine operations. It does not infer the historical provenance of arbitrary constants, detect every extensionally equivalent disguised computation, or turn the syntactic geometric-participation test into a necessity theorem. Full coverage, profile invariance, and support minimization are not asserted by the sound-display diagnostic.

## 14. Integer half-open rectangle induction

Every integer specification has an induction record with exactly:

| Field | Meaning |
|---|---|
| whole | Two point identifiers giving the old rectangle's lower and upper corners |
| next | Two point identifiers giving the proposed successor rectangle |
| pieces | Nonempty list of at most 16 pairs of point identifiers |
| old_index | JSON integer index of the old rectangle in pieces |
| closed_form | Scalar polynomial proposed for the rectangle count |
| increment | Scalar polynomial proposed for the added count |
| base | Rational-string base count |

Every endpoint coordinate of whole, next, and every piece must expand to an affine polynomial in n with integer coefficients. The claim list has exactly one eq claim. Its normalized residual must be

\[
\operatorname{area}(\mathrm{whole}(n))-\mathrm{closed\_form}(n).
\]

For ordered integral corners \(a,b\), the rectangle denotes the set

\[
\{(i,j)\in\mathbb Z^2:
a_x\le i<b_x,\quad a_y\le j<b_y\}.
\]

It has exactly \((b_x-a_x)(b_y-a_y)\) lattice points. Half-open boundaries give unambiguous ownership of adjacent integer cells. Zero-width or zero-height rectangles are permitted and denote the empty set.

### 14.1 CERTIFIED_FREE_THEOREM with cover "induction"

Evidence has exactly axes and order_proofs. Each is a two-element list, one entry per coordinate axis.

Each axes entry is a list of packed polynomials. It must list every distinct symbolic endpoint coordinate used by next and pieces, exactly once, with no added coordinate. The proposed order is part of the certificate.

The corresponding order_proofs entry has one cone certificate for every consecutive endpoint pair. It proves that the later polynomial minus the earlier polynomial is ge zero under integer:lower. Endpoints may coincide at particular n values; symbolic duplicates are forbidden.

The checker verifies:

1. next is exactly whole after substituting \(n+1\) for n.
2. The piece at old_index is exactly whole after polynomial normalization.
3. Both endpoint lists are universally nondecreasing and complete.
4. Every rectangle's lower endpoint index is no larger than its upper endpoint index.
5. On every product of consecutive axis slots, the number of pieces selecting the slot is one when next selects it, and zero otherwise.
6. At start, the area of whole equals base and equals the proposed closed form.
7. The sum of the areas of every piece except old_index equals increment as a polynomial identity.
8. The closed form at \(n+1\), minus its value at n, equals increment as a polynomial identity.

These conditions prove an exact disjoint partition of the successor rectangle, identity inclusion of the old rectangle, and a matching recurrence with a valid base. Coincident evaluated endpoints merely make some slots empty; the checked symbolic partition remains sound.

The integer result reports induction_base, partition_atoms, and the preservation statement. partition_atoms counts the selected symbolic endpoint-slot pairs in the successor, not the number of lattice points at any particular n.

The optional support size is zero because the integer fragment admits no optional axioms. The result reports all_inclusion_minimal_supports as [[]]. It does not claim minimum profile classes or minimum connected parameter strata for this unbounded family. target_truth_classes equal to 1 only records the universally proved target truth.

### 14.2 REJECTED_INCOMPLETE_STRATA with a finite prefix

The cover record specifies prefix_through. Evidence has exactly values, assigning the natural parameter a rational string denoting an integer.

The checker evaluates the claim at every integer from start through prefix_through, inclusive, and verifies nonnegative rectangle side lengths there. The witness must:

- Be an integer strictly greater than prefix_through.
- Have nonnegative side lengths for whole.
- Falsify the declared equality between rectangle area and the closed form.

The result reports the witness, actual_count, and claimed_count. The induction record must be structurally valid, but this negative certificate does not claim that its proposed partition, increment, or recurrence is valid.

Integer specifications have no other accepted substantive verdicts.

## 15. Exact meaning of reported support and profile minima

For real CERTIFIED_FREE_THEOREM results:

| Result field | Exact interpretation |
|---|---|
| minimum_support_size | Least cardinality of a proving subset of the nominated optional axioms |
| all_inclusion_minimal_supports | Every proving subset with no proper proving subset |
| minimum_cardinality_supports | Every support attaining minimum_support_size |
| canonical_cells | Number of cells in the complete canonical parameter partition |
| minimum_profile_classes | Number of distinct verified sign tuples |
| minimum_connected_strata | Number of connected components of the verified profile fibers |

The profile counts are relative to the fixed profile list and this exact family. They are not the least number of diagrams required by all conceivable proof methods.

For minimum_profile_classes, disconnected unions of canonical cells are allowed. Every distinct signature requires a separate stratum, and the union of all cells with that signature attains that bound.

For minimum_connected_strata, the checker forms a graph whose vertices are canonical cells. An edge joins equally signed cells whenever one is a face of the closure of the other, in any codimension. In each coordinate, the face either has the same axis cell, or is a singleton at a finite endpoint of the other's open interval. The number of graph components is the number of connected components of the sign-profile fibers. This uses full face incidence, including a point touching a two-dimensional cell at a corner.

For a finite union of these product cells, each graph component is connected because an incident cell and retained face have connected union. Different graph components cannot connect through an omitted face. Their relative closures within the fiber stay within the same component, so the finite graph components are both relatively closed and relatively open. Consequently, they are exactly the fiber's connected components. Their unions attain the minimum over connected strata, while no connected invariant stratum can meet two such components.

These minima do not require merged strata to be convex, a single canonical cell, a smooth stratum, or provable by a single cone certificate. A minimum subject to any such proof-schema or shape restriction is a different quantity and is not reported.

The support minimum is relative to the finite nominated axiom list and fixed background only. Replacing several nominated axioms by their conjunction changes what is counted. An empty support and a syntactically present geometric measurement do not prove a necessary geometric contribution.

## 16. Complete minimal accepted envelope

The following is a complete public conformance example, not a template. It proves that the quadrance from a point to itself is zero for every real t. Its ring order is \([t,\$answer]\), but no nonzero packed polynomial is needed.

Save this JSON as minimal-certificate.json and run the checker on it. Its spec value is also a complete bare engine input.

~~~json
{
  "version": 1,
  "spec": {
    "version": 1,
    "name": "Zero displacement",
    "family": {
      "kind": "real",
      "parameters": [
        {
          "name": "t",
          "lower": null,
          "upper": null,
          "cuts": []
        }
      ]
    },
    "layout": [],
    "gram": ["1", "0", "1"],
    "axioms": [],
    "construction": [
      {"id": "O", "op": "point", "xy": ["0", "0"]}
    ],
    "observations": {
      "zero": ["q", "O", "O"]
    },
    "claim": [
      {"expr": "zero", "relation": "eq"}
    ],
    "profile": ["zero"],
    "cover": "all"
  },
  "verdict": "CERTIFIED_FREE_THEOREM",
  "evidence": {
    "layout": {},
    "subsets": [
      {
        "mask": 0,
        "kind": "proof",
        "cells": [
          {
            "cell": 0,
            "proofs": [
              {"equalities": [], "terms": []}
            ]
          }
        ]
      }
    ],
    "profiles": [
      {
        "cell": 0,
        "signs": [0],
        "proofs": [
          {"equalities": [], "terms": []}
        ]
      }
    ]
  }
}
~~~

Its accepted result has minimum_support_size 0, all_inclusion_minimal_supports [[]], minimum_cardinality_supports [[]], canonical_cells 1, minimum_profile_classes 1, and minimum_connected_strata 1. This intentionally small example also demonstrates that the verdict permits empty optional support and does not claim indispensable ambient work.

## 17. Resource limits and unsupported cases

The principal structural bounds are:

| Item | Bound |
|---|---|
| Real parameters | 1 to 3 |
| Layout variables | At most 4 |
| Declared cuts per parameter | At most 8 before deduplication |
| Canonical cells | At most 512 |
| Optional axioms | At most 6 |
| Constructed points | 1 to 64 |
| Affine-combination terms | 1 to 32 |
| Observations | 1 to 32 |
| Claim conjuncts | 1 to 16 |
| Profile observations | At most 32, with every claimed observation included |
| Support classifications | Exactly \(2^m\), hence at most 64 |
| Integer pieces | 1 to 16 |
| Symbolic endpoints per integer axis | At most 64 |
| Integer checked prefix length | At most 201 integers |

The lexical, expression, polynomial, and cone bounds stated earlier also apply to intermediate calculations. Exceeding a bound is a rejected certificate, not a proof that no smaller certificate exists.

Only rational model assignments are encoded. A false polynomial claim whose available exact witnesses require algebraic numbers outside this representation may remain INCONCLUSIVE. Likewise, not every true polynomial inequality has a certificate in the supplied cone format; a universally true claim can lack a sign-invariant profile on the declared cells; and a valid theorem can lack the all-subset evidence needed for a certified minimum.

The engine's finite search does not expand the checker language. It may fail even when an accepted certificate exists. The checker does not infer a rejection verdict from unsuccessful search.

## 18. Freeze manifest

The --freeze option reads a JSON record with a files record whose keys are exactly:

- engine.py
- checker.py
- PROOFS.md
- SCHEMA.md

Each value is the exact lowercase hexadecimal SHA-256 digest of that file's bytes. The files are resolved relative to the manifest's directory. Additional top-level manifest metadata is permitted; additional or missing filenames within files are rejected.

The option proves that those four files match the manifest during the check. It does not by itself prove when a holdout was authored, whether an author had seen it earlier, or whether the test was the first attempt. Those are separate protocol facts documented by the freeze and holdout records.
