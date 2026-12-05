# Public parity-part kit

The scalar values are 0 and 1, with addition modulo two. A value can be shown
as an unfilled or filled contact. Names refer to scalar observations, not to
copies of a value. Authors use local namespaces; only declared matches identify
names from different authors.

## The part available to draw

Draw a triangle with three named side contacts. It means exactly that their
three values sum to zero. The allowed markings are 000, 011, 101 and 110.
There is no input side or output side. Rotate the triangle and its labels
together freely. A contact may refer to the same observation as another contact;
the corresponding value is counted once per contact in the parity sum.

Several triangles can use one native observation. Use explicit labelled
identity references for this, or sew sides whose identity is declared equal.
The unrestricted language is not restricted to a flat surface. An intersection
between strokes does not identify observations.

## Authoring and promotion

Assign distinct IDs to all new scalar observations. Give each triangle its
three observation names. Decide which names another author may reference; all
other names are private. A native state is one simultaneous assignment satisfying
every triangle. Local marking checks can verify any supplied full state.

To finish a reusable part, eliminate private names by adding parity equations
modulo two until their coefficients cancel. The resulting equations on exposed
names are the public behavior. Zero equations impose no constraint. If no
private name is left in a single resulting parity equation, display it as a
polygon with one exposed contact per nonzero coefficient. A completed assembly
with several independent external equations is a compound part with those
explicit local rules.

For every feasible exposed assignment, count the number of original private
assignments. In this language that number is 2^d, where d is the dimension of
the solution freedom with exposed values fixed. A count-preserving export
prints d in addition to its external equations. Omitting d promises only
external feasibility.

If a named private observation may be queried later, keep enough phase contacts
and explicit affine formulas to recover it. A count label is not a phase value.
One independent phase bit doubles the number of distinguishable states over a
fixed external assignment.

## Handoff and receiving

Hand over the public exposed names, equations, count policy/exponent, and any
promised phase readback. The recipient can compose using just that interface.
Use a new namespace for their private names. They declare exactly which exposed
names are identified, combine their own equations with the received equations,
and eliminate any observations to be hidden. Add inherited fiber exponents to
the dimension of any newly hidden freedom to recover total state counts.

Two parts with equal exposed relations can be substituted for future
feasibility uses restricted to those exposures. For count-sensitive uses their
fiber exponents must also agree. For later named probes their phase/readback
semantics must agree. No claim is made about an unexported native identity.

## Interchange format for this exercise

A concrete author file may use the following keys: `variables` (distinct
names), `triangles` (arrays of three variable names), `boundary` (exposed names),
and `description` (the intended native construction). An export may use
`boundary`, `equations` (each equation lists the names with coefficient one),
`fiber_exponent`, and `promised_uses`. All equations in this kit have right side
zero. State the entire finite construction; do not leave a diagram unspecified.
