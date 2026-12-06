# Reader contract for the delivered signed-column apparatus

This guide is supplied before the operator chooses questions. The model JSONs
give native calibration scales and an integral coordinate chart; they contain
no later query, target answer, stored history table or native source program.
The interactive HTML implements the acts below. `geometry_reader.py` exposes
the same exact acts with complete traces. It imports no symbolic algebra or
native evaluator.

## 1. Available marks and elementary acts

Use two oriented integer axes. A is a rightward unit command edge, a a leftward
edge, B an upward edge, and b a downward edge. These axes count commands; they
are not the original register axes. A signed power is a labelled run. Its
label has exact integer precision and its uncompressed length is the absolute
power.

Retain the endpoint `(a,b)` and the signed strips swept between horizontal
edges and the horizontal axis. A horizontal edge crossing column j at signed
height h contributes +h unit cells when traversed rightward, and −h when
traversed leftward. A vertical edge changes b and contributes no horizontal
strip. A negative h reverses the sign. Overlapping positive and negative
cells cancel algebraically; the path itself need not be simple.

For a degree-D calibration, read D integer measures:

\[
\nu_k=\sum_j c_j {j\choose k},\qquad 0\leq k<D.
\]

Here c_j is the total signed height in column j. Binomial coefficients use
`j(j−1)…(j−k+1)/k!`, including negative j. The zeroth measure is signed area.
The first is the column-index moment. For D=2, twice the ordinary horizontal
area moment is `J = ν₀ + 2ν₁`, because column j has midpoint j+1/2.

Read a labelled horizontal run from a to a+m at height b by adding

\[
\Delta\nu_k=b\left[{a+m\choose k+1}-{a\choose k+1}\right].
\]

This is a sum of the displayed column weights, valid in either orientation.
Integer/rational addition, multiplication, division, comparison and exact
coefficient arithmetic are allowed reader acts. Their costs are charged;
the picture supplies no unbounded-precision measurement oracle.

The original designer used vertical-edge area R and, for a quadratic law,
the vertical square moment T. These same path measurements are

\[
R=ab-\nu_0,\qquad T=a^2b-\nu_0-2\nu_1.
\]

More generally the vertical binomial moment is
`M_k=b*binomial(a,k)−ν_(k−1)` for k≥1, with M₀=b. This is an invertible
integer change of retained measures, not a new native assumption.

## 2. Replace a long path by D signed columns

There is exactly one integer height list h₀,…,h_(D−1) in columns 0,…,D−1
with the retained measures. Read it from the top-index ruler downward:

\[
h_k=\nu_k-\sum_{j=k+1}^{D-1}{j\choose k}h_j.
\]

These columns are a compact geometric summary. They need not reproduce every
strip of the original path. They have exactly the same native transformation,
as established by the supplied calibration proof.

## 3. Read a native transformation or value

Let p(X) be the model's printed polynomial. At endpoint a the vertical
endpoint mark b has scale p(X). Column j has scale

\[
K_{a,j}(X)=p(X+a-j)-p(X+a-j-1).
\]

Multiply each scale by its signed height and add coefficient marks:

\[
q(X)=b\,p(X)+\sum_{j=0}^{D-1}h_jK_{a,j}(X).
\]

The native function operator is `f(X) ↦ f(X+a)+q(X)`. To apply it to a later
integer polynomial f, translate f's coefficient ruler by a and add q.

For the original integer registers z=(u,v), the model gives integer matrices
C and C⁻¹. Copy z through C⁻¹ to obtain (x,y), then read

\[
(x,y)\longmapsto(x-a,\ y+q(x-a)),
\qquad z'=C(x-a,\ y+q(x-a)).
\]

All chart and coefficient operations must appear in the reading record.
Function states and register states are different sets. The graph-action
proof relates their generated operators, not those state sets by a bijection.

## 4. Construct a later target or certify an obstruction

Choose the desired integer shift a and integer polynomial q before balancing.
The calibration columns `p,K_(a,0),…,K_(a,D−1)` form a rational basis of
polynomials of degree at most D. Write their coefficients as a square ruler
matrix, one native coefficient per row. Balance q against these columns by
exact row operations, keeping the complete row-operation trace.

If q has degree greater than D, its leading nonzero coefficient is an
obstruction. Otherwise there is a unique rational height list `(b,h₀,…,h_(D−1))`.
All histories have integer heights. A noninteger reading gives an obstruction:
clear denominators in that ruler row to obtain an integer dot product that
must be 0 modulo its denominator but is not 0 for the requested coefficients.

If every height is an integer, trace the rectangle at each nonzero column j:

`A^j ; B^h_j ; A ; B^(−h_j) ; A^(−j−1)`.

This returns to the origin and adds the signed column height h_j. Concatenate
the rectangles, then trace `A^a ; B^b`. The sequence of oriented edge labels is
an actual native command history. This protocol promises a history, not a
shortest history. Its complete unit length is reported separately from its
run-length encoding.

An arbitrary native two-register polynomial target can also be entered.
`query_adapter.py` explicitly conjugates that map by the delivered chart. Its
first displacement must be a constant −a and its second must depend only on
x. A nonzero violating coefficient is an obstruction. If it has that shape,
the second displacement r(x) gives `q(X)=r(X+a)`, after which the same ruler
balance applies. This injection is disclosed coordinate arithmetic, not
another recognition or native-search stage.

## 5. Compose, compare and invert

To compose two paths P then Q, translate Q so its initial point is P's final
point. Add endpoints. For each moment layer k, account for both translated
column weights and the horizontal strip below Q:

\[
\nu_k(PQ)=\nu_k(P)
+\sum_{i=0}^k{a_P\choose k-i}\nu_i(Q)
+b_P\left[{a_P+a_Q\choose k+1}-{a_P\choose k+1}\right].
\]

The two paths denote the same native transformation exactly when their
endpoints and all retained measures agree. Reverse oriented edges to invert
a history. Every path move is legal because all four native commands are
verified bijections on every integer register pair.

## 6. Resource and evidence rules

A fixed degree-D apparatus uses D+2 integer counters and D normalized signed
columns, plus the native polynomial calibration and coordinate chart. Its
instructions are fixed before the query. Labels, requested polynomials,
traces, pages and integer arithmetic are additional resources. Neither a
finite viewport nor a bounded number of counters bounds their bit storage.

The supplied reader performs O(KD²) integer operations on K labelled runs
using its direct binomial implementation, O(D³) rational operations for a
target balance, and at most O(D³) integer operations for gluing/normalizing.
Integer multiplication and rational arithmetic are not constant-time in
bit complexity. Native input injection and polynomial readback are charged
separately. Expanding a witness requires its reported number of unit edges.

An independent reading should record the question before its first balance,
then retain strip changes, calibration rows, integer-height readings,
boundary labels, native values and any obstruction. Native programs and the
prepared symbolic solver are reserved for a later audit, after the operator's
answers have been frozen.
