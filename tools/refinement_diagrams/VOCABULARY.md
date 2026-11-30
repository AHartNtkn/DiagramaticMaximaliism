# Frozen mathematical and visual vocabulary

Version: q54-refine-1. This file is part of the frozen fingerprint. There is no
learned, networked, or externally supplied proposal stage. All construction
knowledge is listed here and implemented in the frozen source files.

## Mathematical data types and operations

1. A finite list of distinct labelled states, finite maps, Boolean predicate
   tables, and partial endomaps. Equality is equality of list indices after
   parsing names. The order of states is a display convention, not a relation
   asserted by the subject.
2. Rational numbers, vectors, symmetric matrices, exact addition, subtraction,
   multiplication, division by a nonzero rational, equality and order. No
   floating-point arithmetic is used for mathematical construction/checking.
3. Coordinate indicators delta_i(s), with value 1 at state i and 0 elsewhere;
   their nonnegative linear combinations. Each state realizes one coordinate
   ray. Finite-valued features admit equality indicators and pointwise products.
4. Linear forms and their squares. A square is nonnegative on every real vector.
   Matrix multiplication, transpose, exact inversion, and rational invertible
   changes of variables are available. The generator never samples real x to
   establish a universal claim.
5. Partial-map totalization into a tagged sum T + {Disabled}. The internal code
   len(T) names Disabled; it is not an element of T, even if a target is named
   'disabled'. Compose the edit with the projection on its defined inputs.

## Substantive common synthesis rules

**REFINE / split_search.** A proposal gives a coefficient vector or matrix P
and an integer cost tuple. Sort proposals lexicographically by cost, select the
first, and construct R = F - P. Emit the exact identity F = P + R. A signed
identity is permitted; nonnegativity requires separate observed signs. This
returned residual is the next expression searched, not a post-hoc annotation.

**ZERO_FACE.** For certified nonnegative coefficients c_i, infer

    sum_i c_i w_i = 0  iff  w_i = 0 for every i with c_i > 0,

provided w_i >= 0. Return both zero-coefficient indices and positive-coefficient
indices. Finite premise support, quadratic kernel columns, and edit-fiber
membership consume those returned index lists. A disabled rule cannot produce
that inference; no subject-specific substitute is registered.

**QUOTIENT.** Given a finite list of rational coordinate tuples, identify exactly
the equal tuples, retaining the complete list of source indices for each class.
Distinct states are never identified in the source view. The proof view may
identify equal coefficient tuples; a witness index reverses that forgetting.

**EMBED.** Turn one observable into a signed rail, or two observables into a
coordinate plane. For each axis, sort the exact distinct rational coordinates
and zero. Embed this ordered list at equally spaced ranks. This rule preserves
only order, equality, and incidence with zero. No inference uses pixel lengths,
areas, angles, convexity, or affine interpolation of this rank chart.

## All subject-specific proposal rules

These rules are authored mathematical construction knowledge. They are not
claimed to have been learned or invented by this run.

### Boolean implication

For a premise set Gamma and conclusion Q propose

    G = sum(P in Gamma) (1-P),   H = 1-Q.

Empty sums equal zero. Propose H as a distinguished part of G. The common
REFINE rule constructs the previously unspecified residual R = G-H. Try the
unit scale first. If the selected premise support has no H=1 state, also propose
alpha = max{H_i/G_i : G_i>0}; retain this additional construction when 0<alpha<1.
Its residual is produced by the same REFINE rule from alpha*G and H. The chosen
coordinates are (residual coefficient, distinguished-part coefficient).

This goal-extraction/part-selection policy is specialized to Boolean implication.
It is not advertised as generic discovery of an arbitrary implication proof.
The code does not include a finite-domain drawing template or a supplied hull.

### Symmetric quadratic form

The residual starts as C^T A C, with the input chart C or the identity. For each
active nonzero diagonal R_jj=d, propose the single square d*l^2, where
l=R[j,:]/d. The proposal cost is, in order: number of nonzero coefficients of l;
total bit lengths of its numerators and denominators; pivot index j. The common
REFINE rule returns R-d*l^T*l. Its jth row and column vanish and j becomes
inactive. The emitted original-coordinate form is l*C^-1.

If every active diagonal is zero and R is nonzero, choose the first active pair
i<j with R_ij != 0. Substitute z=E z', where E is the identity with E[j,i]=1.
This is the authored elementary shear proposal. It exposes diagonal 2R_ij and
does not decide definiteness. Continue the common refinement search. When the
residual is zero, append the remaining coordinate forms with coefficient zero.
The generated L is invertible; B=L^-1. Coefficients are embedded by EMBED.

This coefficient-cancellation proposal is supplied. The entire diagonalization
is constructed through successive common residuals. No quadratic-specific
renderer is used.

### Finite projection and partial edit

Compose/totalize the supplied projection and each edit to obtain its outcome
feature. For a target t, propose selection defect c_i=1[pi(i)!=t]. ZERO_FACE
returns the selected atom indices. Start with their indicator F. On every
iteration ZERO_FACE(F) returns the live positive support; propose

    P_i = F_i * 1[outcome(i)=a]

for each outcome value a on that support, ordered by target-list index with
Disabled last. REFINE returns the residual for the next iteration. ZERO_FACE(P)
returns the exact indices and one witness of the new alternative. Stop only
when the returned residual is zero. No outcome class or witness list is supplied
by the input or precomputed as the answer of a different solver.

## Visual and gesture grammar supplied by the system author

- A labelled distinct state is a separate rounded rectangular token. Names have
  no inferred geometric meaning. The token can be selected by pointer or keyboard.
- A finite-map fiber is a labelled region with its source tokens. Equal
  projection values select the same region. A quotient view has one token per
  target, plus a crossed token for the disjoint disabled outcome.
- A defined map is a directed path between tokens. An enabled self-map is a
  loop; it is distinct from the disabled crossed token. An edit click follows
  the selected source's exact path. Preview uses a dashed destination outline.
- A projected alternative is a directed path to a discrete target token. The
  path stores one exact source witness. Activating the path or its button
  highlights that source and its original transition. No segment interior is
  a possible target. Only tokens denote states/outcomes.
- Groups are stacked in input-target order and source tokens are laid out in
  two columns. The source/target panes are adjacent when the viewport permits;
  otherwise the user scrolls. Labels, complete tooltips, and member details
  remain available when a preview is abbreviated.
- Mathematical coefficient tuples become rail/plane marks. Nonnegative
  quadrants are lightly shaded, but color is redundant: zero incidence and
  above/right relations supply the observations. Every mark is labelled by an
  identifier and exact rational ticks.

These are reusable style rules, not discoveries of glyph design. The generator
discovers which terms, residuals, supports, coefficient classes, outcome
distinctions, witnesses, and paths instantiate them. The required input author
does not supply any of those constructions, coordinates, glyphs, or gestures.

## Observation grammar and trust boundary

An observation is `{plot,mark,axis,relation}`, where relation is exactly one of
`lt`, `eq`, `gt` relative to that axis's zero tick. There is one observation per
mark-coordinate. The checker binds every mark to exact coefficients, checks
the ordered tick lists, and verifies the observation. No 'implication holds',
'all data is safe', whole-table test, or unrestricted graphical query is an
observation. A certificate can be checked in a process with only checker.py,
input JSON, construction JSON, and observations JSON. Answer labels, equations,
and explanatory prose are not premises of its proof.

An SVG/HTML raster is an aid to reading the certified scene. Arbitrary rational
incidence is not inferred from antialiased pixels. A reader can inspect exact
ticks; the checker checks the mathematical scene and its observations. Positive
scaling, translation, scrolling, and rerendering preserve the inference when
axis directions and labelled zero ticks remain explicit. Strictly increasing
re-embedding of each coordinate preserves these observations. Reflection needs
the corresponding reversal of the indicated order; unlabeled reflection does
not preserve the reading convention.

## Additional trace records

SEARCH publishes every candidate coefficient array, cost, and selected index.
SUM publishes premise defect terms. SCALE_CANDIDATES publishes ratios. CHART,
COORDINATE, and NULL_COORDINATE record mathematical chart identities and are
replayed independently. TOTALIZE_COMPOSE records the partial-map composition.
REALIZE_RAY records a source witness. These descriptions are not hidden proof
oracles; the checker verifies the primitive identities and input-bound results.

## Exact implemented scope

Every nonempty finite Boolean table with valid queries; every rational symmetric
matrix of positive finite order, optionally with a rational invertible chart;
and every finite surjection with at least one named partial endomap, including
the empty surjection. The implementation terminates mathematically on these
finite inputs, subject to available memory/time. It is not a parser or complete
solver for arbitrary mathematics, and does not optimize human comprehension.
