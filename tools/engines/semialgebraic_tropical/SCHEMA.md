# Q89 exact certificate protocol

## Files and invocation

The synthesizer is `python3.12 -I engine.py INPUT OUTPUT`. Verification is
`python3.12 -I checker.py INPUT CERTIFICATE`. The checker can synthesize to stdout
with `--synthesize`. The engine invokes that executable: there is one algorithm
implementation. Verification recomputes all claims from INPUT. It never treats a
claimed sign, interval, graph edge, topology count, or digest as an axiom.

An input has exactly `schema` and `jobs`:

```json
{"schema":"q89.exact.v1","jobs":[{"kind":"univariate","f":["-2","0","1"],"g":["0","1"]}]}
```

A certificate has exactly `schema`, `input_sha256`, and `claims`.
`schema` is `q89.certificate.v1`; the digest is SHA-256 of canonical input bytes;
`claims[i]` is the recomputed result of `jobs[i]`.

Canonical bytes are ASCII JSON with keys sorted, separators `,` and `:`, no
insignificant whitespace, and no trailing newline. Packaged files add a newline,
which is not part of the input digest. Duplicate JSON keys, JSON decimal numbers,
NaN and Infinity are rejected. JSON integers denote exponents, indices and counts;
coefficients are reduced rational strings. Typed canonical JSON comparison
prevents a Boolean from being accepted in place of an integer. Files over 64 MB
and envelopes over 512 jobs are rejected as explicit resource limits. Arithmetic
has no precision tolerance or numerical cutoff.

`input.schema.json` specifies structural constraints. The executable also checks
variable-dependent arities, reduced fractions, suffix quantifier order, duplicate
support points and mathematical preconditions that JSON Schema cannot express.

## Rational and polynomial encodings

A rational is `"0"`, an integer such as `"-2"`, or `"3/7"` with coprime numerator
and positive denominator. `"-0"`, `"01"`, `"2/2"`, `"1/0"`, decimal strings and
JSON numeric coefficients are invalid. Univariate coefficient lists are in
ascending powers. Sparse multivariate terms are `[coefficient,e1,...,en]` in the
listed variable order. CAD and identity expressions combine duplicate monomials
and remove zero terms. Tropical support and affine-pullback polynomials reject
duplicate exponents; their coefficients must be nonzero.

## Job kinds

### `univariate`

Required: `kind`, `f`. Optional: `g`, default `["1"]`. `f` has positive degree
after trailing-zero normalization. `g` may be zero. The result records Newton
sums, the rational Hermite matrix, signature/rank/inertia, exact scalar
congruence, genuine pivoted block LDL, squarefree Sturm chain, signs at infinity,
ordered root isolators, multiplicities, Thom signs, and signs of `g`.

The primary Hermite matrix uses multiplicity-weighted Newton sums of the original
polynomial. Its signature equals the Tarski query over distinct real roots.
Its rank counts distinct complex roots at which `g` is nonzero. The Hermite signature
for g=1 must equal the independently computed Sturm count.

### `cad`

Required: `kind`, `variables`, `polynomials`. Optional: `formula`, `quantifiers`,
`root_polynomial`. Variable names are distinct nonempty strings. There is no
fixed dimension restriction. The terminal quantified suffix is ordered from
outermost to innermost, for example `[{"var":"x","kind":"forall"}]` after
free variables `a,b`. Boolean formulas have the following forms:

- `{"op":"=","poly":0}`, with any of `= != < <= > >=`.
- `{"op":"and","args":[...]}` and `or`; empty arguments mean true and false.
- `{"op":"not","args":[...]}` with one argument.
- `{"op":"implies","args":[...,...]}` or `iff` with two arguments.
- `{"op":"true"}` or `{"op":"false"}`.

Each atomic formula compares an indexed polynomial to zero. Projection uses all
coefficients, all reducta, principal subresultant coefficients against derivatives,
and pairwise principal subresultant coefficients. Every returned cell records its
parent, level, dimension, section/sector status, ordered position, sample, sign
vector and children. The parent records the exact lifting Sturm chain and all
root isolators, including identically nullified polynomials. Quantifier truth is
computed bottom-up; an existential truth or universal falsity records a witness
child. No open-cell-only shortcut is used.

`root_polynomial` adds the specialized degree, distinct real root count, distinct
real/nonreal repeated-root counts, a Hermite proof, and the repeated-root gcd on
the next-to-last level. Nullified polynomials have degree `-1` and an explicit
`"infinite"` root count.

Wall records compare the two neighboring sectors across a section. For a
parameter plane, only dimension-one sections between dimension-two sectors are
called chamber walls; lower-dimensional comparisons are separate. An additional
CAD with the parameter coordinates exchanged covers vertical arcs. The two
charts form an atlas; they are not claimed to be one common CAD or a complete
cross-stack adjacency graph. A complex-only collision label requires full degree,
squarefree neighboring fibers, equal neighboring real counts, and repeated
nonreal but no repeated real roots on the wall. Persistent degeneracies, mixed
degree-loss events, real collisions with equal side counts, and vertices have
separate evidence and labels.

### `tropical`

Required: `kind`, `terms`. Optional: Boolean `viro`, default true. Each term is
`[i,j,coefficient,weight]`; the distinct nonnegative integer exponent pairs must
span a two-dimensional polygon. Coefficients and weights are rational strings.
The convention is `min(weight+iX+jY)`.

The result gives the Newton hull and lattice counts; complete lower support
planes and slack values; regular subdivision polygons and edge incidences;
dual rational vertices; bounded edges and rays; primitive integer directions;
lattice multiplicities; and a zero balancing vector at each vertex. Coplanar
facets are retained as polygons, not arbitrarily triangulated.

If every lower polygon is unimodular, Viro data records four reflected sign
sheets, midpoint segments, primitive-normal parity gluings, and distinct graphs
for the real torus, affine plane when applicable, and real toric compactification.
For a standard degree triangle it also records projective oval/pseudoline counts
and an oval-nesting forest. Harnack comparison uses the compact nonsingular
curve's genus, not the number of affine intervals. Nonprimitive inputs retain
valid tropical output and explicitly decline primitive Viro topology.

The generic Viro scope is `exists epsilon>0, for every 0<s<epsilon`; finite
parameter 1 is never certified by signs alone. PROOFS.md proves a separate
explicit finite parameter bound, whose polynomial identity and sign obligations
are included among the baseline jobs.

### `plane_double_cover`

Required: `kind`, `h`, where `h` is a nonconstant rational polynomial in ascending
powers with nonzero last coefficient. The subject is the affine set `y^2=h(x)`.
Sturm isolation and successive gcds give ordered distinct roots and their
multiplicities. Leading sign and multiplicity parity give every interval sign.
Each positive interval gives two arcs; their finite endpoints are identified at
real roots. A root with negative intervals on both sides is an isolated point.
The result records the exact topological graph and connected components. Its
infinity endpoints are excluded from the affine set. For degree three, a separate
projective graph identifies the two ends at the unique smooth point at infinity.
Genus, oval, and pseudoline counts are asserted only for nonsingular cubics.

### `affine_pullback`

Required: `kind`, `source`, `map`, `target`. Source and target are bivariate sparse
polynomials. The map is `[[c,p,q],[d,r,s]]`, meaning
`x=c+p*u+q*v, y=d+r*u+s*v`. The determinant must be nonzero. Exact expansion must
equal the stated target. The returned determinant and expanded polynomial certify
an affine bijection and its projective extension.

### `polynomial_identity`

Required: `kind`, `variables`, `left`, `right`. Expressions use `poly` with
`terms`, `add` or `mul` with an argument array, `sub` with two arguments, and `pow`
with `base` and a nonnegative integer `exponent`. The checker expands both sides
over the rationals and requires identical coefficient dictionaries. The result
gives the common expansion and an empty difference.

## Algebraic samples

A rational sample coordinate is a string. Otherwise the coordinate is a finite
ordered tower descriptor with `type: real_algebraic`, `defining_polynomial`, a
rational open `isolating_interval`, `expression`, and `squarefree: true`. It
means the polynomial expression evaluated at the unique root in that interval.
Coefficients may be descriptors over the preceding ordered field. Equality means
equality at the specified real embedding, not identity of stored coefficient
lists. A gcd plus Sturm count decides zero; isolator refinement decides nonzero
signs. Reducible defining polynomials are allowed. **No irreducibility or minimal
polynomial claim is made.** This is a finite exact certificate; minimality is not
needed for the signs, truth values, or topology proved here.

## Soundness boundary

The mathematical proofs justify the algorithms. Recomputing a certificate detects
forgery but does not by itself prove the implementation free of defects. Distinct
Sturm/Hermite methods, two rational inertia decompositions, exact identities,
independent JavaScript arithmetic, malformed-input tests, and the post-freeze
holdout provide additional checks. The general cell tree does not compute all
planar incidence or all bivariate isotopy types. Exact topology claims in the
package use the explicitly proved double-cover and affine-transport constructions,
or the stated Viro scope. SVG coordinates and curved strokes have no proof role.
