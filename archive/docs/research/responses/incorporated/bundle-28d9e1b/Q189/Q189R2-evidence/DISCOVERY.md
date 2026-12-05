# Public discovery procedure, fixed before the holdout source

## Native evidence

Input a prime p, finitely many named scalar observations, and a finite table R
of allowed simultaneous values in F_p. Supply the actual native operations:
renaming, agreement on observation identities, identification if permitted,
and existential hiding. Declare any available value pins separately. A requested
valuation can be an observation without being an available construction.

The structural procedure applies when each nonempty source relation is affine.
This is checked from the table, not promised by a proposed drawing. Empty
relations have an explicit contradiction result. The intended range is the
native closure of the supplied relations and resources under the supplied
operations, defined before any graphical notation.

## Discover candidate parts

1. Select a table row a. Compute a basis for the span U of all r-a. Check that
   a+U has exactly the rows of R. This rejects nonaffine inputs to the structural
   procedure; it does not claim that nonaffine subjects lack a notation.
2. Compute the annihilator W=U^perp. Its vector h means the native equation
   h*x=h*a. Enumerate all nonzero h modulo multiplication by a nonzero scalar.
3. Retain rows with inclusion-minimal support. Call these circuit rows. For each
   circuit with support S, its one-equation relation is exactly the native
   projection of R to S. Print that projection certificate, not only a nickname.
4. Enumerate the independent circuit subsets spanning W. They are all the circuit
   bases. Each reconstructs R by agreement of its factors. Charge the number of
   scalar incidences and each distinct rule that an author must learn. Return
   all tied incidence-minimum bases. Do not silently choose one based on input
   row order. If no empirical or task cost orders rival alternatives, return the
   alternatives with their exact costs and capabilities.
5. Unary pins, repeated-variable identifications, and sections obtained using
   supplied pins can produce further reusable relations. Every extra factor
   needs an explicit native construction certificate. A factorization that
   reconstructs one source after hiding a helper does not by itself authorize
   its factors as independently reusable parts.

For general finite, nonaffine relations a complete finite fallback is available:
enumerate every coordinate projection and every family of these projections;
retain precisely the families whose agreement equals the original relation.
This searches multiway covers, not only recursive binary cuts. It is complete
only for projection-derived factors without new helper observations. Charge
the enumerated tables and do not call a failed proper-projection search a
proof against other decompositions.

## Derive the public drawing convention

An equation with s nonzero coefficients gives an s-contact cell. The contacts
refer to observation identities; they are not inputs and outputs. Each contact
shows its coefficient and field-value marking rule. A state of the cell is
legal exactly when the weighted sum of its contact values equals the printed
constant. The rule uses s field operations instead of a table of p^(s-1) rows.

For p=2 and all coefficients one with constant zero, draw an s-sided parity
patch: its side marks admit exactly the even selections. Joining named side
references means equality of their scalar values. Cell orientation does not
create a direction of computation. Thus a derived three-coordinate equation
gives a triangular parity patch; a four-coordinate equation gives a
quadrilateral patch. Neither arity is supplied to the discovery procedure.

Use explicit identity references for arbitrary joins, including more than two
cells using one observation. Crossing strokes do not identify observations.
If a flat patch layout is desired, enumerate cyclic side orders and edge
identifications and use only a layout whose declared incidences match the
native agreement. Flat surface sewing is an optional stricter physical
contract; it must not silently exclude native joins. The reference-cell edition
implements all finite native assemblies.

## Promote any completed finite assembly

Translate its cells and declared identities to a finite linear system. Let B
be the observation identities retained for later agreement; H is the set to
hide. B is chosen by the intended native use, not by a preassigned geometric
perimeter. For a group within a larger construction, retain every observation
referenced outside that group, as well as every required public observation.

1. Row-reduce with H columns first. Retain all linear combinations with zero H
   coefficients, then restrict to B. These are the exact boundary equations.
   Merely dropping H columns is incorrect.
2. The boundary relation is affine. Apply the same circuit/basis discovery to
   it. Its new cells are reusable parts in their own right. Keep an expansion
   certificate tying the new rule to the actual original assembly.
3. For feasibility-only use, expose only that relation.
4. For counts of hidden scalar assignments, also expose d=dim ker(projection
   to B). Every feasible boundary assignment has p^d hidden extensions.
5. For named later probes, restrict their linear forms to that kernel. Select
   a basis of the restrictions and expose those probe values as phase handles.
   Print the affine decoder for every promised probe. The number of handles is
   the rank of those restrictions; the remaining hidden multiplicity is
   p^(d-rank). Counting information alone is not a named probe.

Every part promotes by this procedure, including parts built from previously
promoted parts. If private observations might later be referenced, they must
be in the promised-probe list or recoverable from the exposed phase data.

## Hidden helpers and native admissibility

A parity equation may be split across a fresh partial-sum observation if its
smaller parity factors are already natively constructible. The helper is then
uniquely determined by the original values, so the refinement also preserves
the number of original assignments. Record which native linear form the helper
denotes before allowing it to be referenced later.

In particular, four-coordinate even parity alone is invariant under simultaneous
bit-complement; agreement, identification and hiding preserve this invariance.
A three-coordinate even-parity part is therefore unavailable from that source
without further resources. An available zero pin supplies it by fixing one
coordinate of the four-coordinate relation to zero.

## Handoff

Give authors the discovered cell rules, field-value marks, explicit identity
convention, promotion rule, and any selected count/probe policy. They do not
need the original source table. The next author may assemble cells, expose or
hide named observations, promote a finished assembly, or substitute another
part with the same promised interface semantics. Native readback is the
solution relation of the assembled equations; marked states can be checked
locally cell by cell.
