# Q189 R2 — discovery, authoring, promotion and reuse

This complete reference engine requires Python 3.10 or later and uses only the
standard library. It reads a finite native relation table over a prime field;
it does not receive a circuit library or a decomposition oracle.

The implemented native class permits renaming, independent copies, agreement,
coordinate identification and existential hiding. A brief omitting any of
these operations is outside the current engine's complete native-range claim.
Supplied value pins and independent free scalar resources are separately
declared and checked. DISCOVERY.md and PUBLIC-PARITY-KIT.md are frozen protocol
inputs to the independent exercises; the report states the final precise scope.

## Commands

```sh
python3 q189_discovery.py selftest
python3 q189_discovery.py demo --out-dir demo
python3 q189_discovery.py discover demo/six-observation-source/native.json --out-dir recovered
python3 q189_discovery.py assemble demo/six-observation-source/public-kit.json demo/six-observation-source/minimum-assembly.json --out-dir rebuilt
```

The discovery command validates that the table is affine, derives its direction
space and annihilator, discovers every support-minimal equation up to nonzero
scalar, checks the native projection for each equation, and enumerates all
independent circuit bases. It reports exact attachment-incidence costs and all
minimum bases. Part types are then identified up to argument permutation and
uniform nonzero scaling of an equation. Their argument symmetries are computed.

The public kit describes every discovered type by its exact local equation.
The authored file supplies variable names and instances of those types. An
instance has a `type` and an `arguments` list in the public kit's parameter order.
Equal argument names denote one native variable. Repetition within a list is
permitted and adds the corresponding coefficients modulo the field prime.

Pins are accepted only when the source's `allowed_pins` explicitly permits the
requested value. Zero and one pins are not silently added to a source language.
An unused declared observation is also permitted only when a source coordinate
has a full scalar projection, or the native input explicitly declares
`free_scalar_resource: true`. A stock of fixed observations does not silently
acquire independent free choices. The public kit records this derived resource.

## Independent authors, held-out source and diagnostics

~~~sh
python3 projection_search.py selftest
python3 author-a-check.py
python3 author-b-check.py
python3 holdout_designer_check.py
python3 integration_check.py
python3 diagnostics_check.py
~~~

Author A chose the five-triangle construction in author-a.json. Its public
export has five contacts, two equations and multiplicity two; it omits all
private equations and private names. Author B received only that export and
the frozen public kit, and chose its continuation in author-b.json. The final
public assignments are 000 and 110, each with eight underlying native states.
The separate checking scripts preserve the authors' independently derived
calculations. integration_check.py then expands the private identities after
the handoff and verifies the result against all 4,096 full assignments.

holdout-source.json was generated in a separate context without the discovery
procedure or the earlier example. The fresh designer received only that raw
table and DISCOVERY.md. Its independently written holdout_designer_check.py
recovers seven circuits, 29 bases and the minimal phase needed for its chosen
copper query. holdout-generator.json was unsealed after the design was recorded;
diagnostics_check.py also verifies that it generates exactly the recorded table.
These are formal agent/process exercises, not human usability measurements.

diagnostics_check.py additionally checks the duration language, count-equal
parts with different named probes, and different meanings of latent helpers.
diagnostic-results.json and integration-results.json record executed results.
The report gives the proofs and interprets their limits.

## Full worked demonstrations

`demo/six-observation-source/native.json` is the eight-assignment source table.
It gives seven discovered circuit equations: four on three observations and
three on four observations. There are 28 circuit bases: four of incidence cost
9, twelve of cost 10, and twelve of cost 11.

`demo/native-change-a-zero` changes the native relation by retaining only states
whose observation `a` is zero. Discovery now finds a unary zero constraint, two
binary constraints, and four ternary constraints. The minimum basis cost is 8.

`demo/even-four-transfer` is a separately supplied even-parity relation on four
observations. Every proper projection is unconstrained, so projection discovery
returns one four-argument part. A ternary split is valid if the native resources
also supply a zero pin; it is not independently definable from the unpinned
four-parity source, whose entire native construction closure is invariant under
simultaneous bit complement. The tests check the projection and split facts.

`demo/new-author` builds a different relation from the public ternary parts.
`demo/reused-completed-part` uses that completed assembly as one reusable macro,
then supplies a native pin. Both directories give actual native readback.

## Macro interfaces

For a fragment with affine relation `R`, choose the native observations on which
future contexts may agree (`boundary`) and any native coordinate values that
future use must still recover (`preserve_probes`). The engine computes:

- the exact affine relation on the boundary;
- the direction vectors invisible at that boundary;
- a rank-minimal set of additional field-valued phase handles for the requested
  probes;
- an affine decoder for every requested probe;
- the remaining number of hidden assignments for each public assignment.

Every nonempty affine fiber has cardinality `prime ** exponent`. The promoted
macro stores that exponent rather than an assignment-by-assignment table. The
engine always retains exact counts when its input part types retain them. If a
part deliberately sets `hidden_multiplicity_exponent` to `null`, later count
answers become unknown, while the affine feasibility relation remains exact.

For the six-observation source, boundary `d,e,f` has ternary parity and two
hidden assignments per boundary state. Preserving all of `a,b,c` requires only
one additional field value, chosen as `a`; the other two values are recovered
by the generated decoders.

`assemble` writes `macro-kit.json`. Its macro can immediately be used by another
`assemble` command. Native identities are renamed through the macro's argument
list; its hidden multiplicity composes multiplicatively. Choosing a new boundary
then adds the newly hidden affine fiber exponent.

Promised native probes remain part of that public macro type, with their affine
decoders. An instance can bind a preserved probe to an external observation, for
example `"probes": {"b": "measured_b"}`. The engine imposes the decoder equality
without reopening the original assembly. The external name must be declared in
the authored file's `names`. This matters even when no additional phase value is
needed: two latent decompositions can define different boundary-determined
probes, so their decoder metadata must not be erased.

## Programmatic interface

- `AffineRelation.from_rows(p, names, rows)` recognizes a native affine table.
- `AffineRelation.from_equations(p, names, equations)` constructs and solves a
  finite affine specification, including inconsistent specifications.
- `.rows()` returns actual native assignments.
- `.equations()` returns a canonical affine equation system.
- `.project(boundary)` computes existential hiding.
- `.fiber_kernel(boundary)` computes the invisible native directions.
- `.promote(boundary, probes=(), inherited_exponent=0, identifier="M")` derives a
  complete reusable macro interface and native probe decoders.
- `discover(relation, allowed_pins=(), free_scalar_resource=False)` discovers
  circuits, bases and a public kit.
- `assemble(kit, authored)` reads a public assembly; the result has `.relation`,
  `.promote(...)` and `.total_count()`.

## Visual convention and costs

SVG output uses separate relation polygons with named arguments. Equal names
give native agreement; placement and stroke intersections do not. Nonunit
coefficients, affine constants, pins and nontrivial hidden multiplicities are
visible. Every cell prints every actual affine equation, including completed
parts with several equations. Long native names use explicitly mapped local
slots. Bound preserved probes print their decoder equalities as well. Thus the
SVG supplies the local constraints without requiring an opaque macro lookup.
Arbitrary multiway agreement is allowed, so the engine does not claim
that every accepted assembly is a planar manifold or a triangulated disk.

The engine enumerates assignments, dual-space rays, basis subsets and argument
permutations. These tasks can be exponential or factorial. It is an exact small
reference implementation, not a claimed polynomial-time optimal notation
designer. The mathematical interface construction and its probe-rank proof do
not require enumerating a table of all future contexts.

`selftest-results.json` records the executed finite checks. These include all
affine relations over the two-element field through four coordinates, all
affine relations over the three-element field through three coordinates,
projection and multiplicity identities, exact probe recovery, discovery under
re-description, aliasing, a native law change, and a nonlinear-input rejection.
The report supplies the unbounded proofs; these checks verify the program.
