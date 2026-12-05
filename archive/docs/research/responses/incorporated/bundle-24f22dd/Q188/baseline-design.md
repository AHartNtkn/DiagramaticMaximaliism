# Frozen baseline design: a movable gap for a labelled spanning tree

This design is fixed before reading the withheld changes to the native brief.
The independent native brief is `briefs/main_native_brief.md`.

## Native semantics and permission

The state is a subset T of E = {AB, BC, CD, DE, AC, BD, CE, AE} on
V = {A,B,C,D,E}. Native equality is equality of edge subsets on these fixed
labels. Legal states have four edges and connect every pair of vertices.
The supplied brief authorizes every transition between legal states. It asks
for AE to become an edge, starting from T = {AB,BC,CD,DE}. It supplies no
preferred final tree or editing operation.

## Added design policy

Use inclusion-minimal changed supports for one requested edge membership.
For a desired absent edge e, enumerate all legal Y with e in Y, form
D_Y = T symmetric_difference Y, and retain D_Y precisely when no strictly
smaller D_Z exists by set inclusion. Retain every incomparable survivor.
This is the designer's local-change policy; it is not a restriction on which
transitions the native brief authorizes.

The enumeration uses the native predicate, not a table of permitted swaps or
final states. An implementation may later use the proved equivalent traversal
algorithm. The full legal graph has 256 candidate edge subsets, so exhaustive
derivation is practical on this brief.

## Derivation of the control

Let e join u to v. T has a unique u-to-v path P. The union U = T union {e}
has one cycle C = P union {e}. Every tree Y with e in Y must omit an edge
f of P; otherwise it would include C. For every such f, U minus {f} is a
tree and has changed support {e,f}. Therefore every minimal changed support
is exactly {e,f}, and every f in P supplies one minimal outcome.

The family U minus {h}, with h in C, is therefore indexed by exactly one
missing cycle edge. Use h as the interaction coordinate. Its exact inverse is
T_h = U minus {h}. Only the outcomes with h != e accomplish the current
request. They are all exposed; none is selected by a solver.

The cycle's endpoint-incidence relation determines a cyclic order. Draw that
order as a regular polygon with the native vertex and edge labels, and draw
the missing edge as a gap. The polygon size and its labelled order are
derived from the cycle. Starting corner, reflection and scale are display
conventions. They never decide a native outcome. Other native edges remain
visible in a separate graph with exact edge-set readback; their drawing
positions do not give them native adjacency.

## Physical semantics

The operator selects a desired absent edge in the native graph. The generated
cycle chart shows the current gap on that edge. The operator drags the gap
to a labelled removable edge f, or activates that edge's labelled drop target
by keyboard/click. A valid release atomically replaces T by U minus {f}.
During pointer movement T remains unchanged. The potential cycle U is an
explicit preview, never a claimed legal intermediate state. A release outside
all targets cancels. A stale or illegal release is rejected. Then the chart
is regenerated from the current native state for the next request.

The figure promises four precise consequences: the desired edge becomes
present, the chosen edge becomes absent, all other edge memberships stay
fixed, and the result is a spanning tree. Degree feedback is
deg_new(w) - deg_old(w) = [w is an endpoint of e] - [w is an endpoint of f].

## Repeated operations and guards

The same derivation applies to every tree of this fixed graph and every absent
edge. When required edges R and forbidden edges D are imposed, filter the
legal predicate accordingly. A locked edge cannot be the new gap; a forbidden
desired edge cannot be inserted. If every edge of P is required, the intended
insertion is impossible, since every permissible state would include a cycle.

For any legal target tree S, choose e in S minus T and f on C minus S. Such
f exists because S is acyclic. The exchange increases |T intersection S| by
one, preserves every required edge, and adds no forbidden edge. Repeating
reaches S in |S minus T| exchanges. That number is minimal among one-insert,
one-delete gestures. No full target S is used in the live interaction.

## Resources to charge

Supplied: finite vertex/edge incidence, legal-state predicate, initial state,
permission for replacements, intended edge membership, and ordinary pointing.
Added: the minimal-support policy, finite predicate enumerator, incidence
traversal, inverse-coordinate argument, labelled polygon layout, graph
renderer, exact readback, hit regions, commit/cancel semantics and guards.
The gap metaphor is a designer's choice justified by the one-missing-edge
coordinate. It is not uniquely forced by the equations and is not a claim of
the globally best interface. Equally expressive grammar search may reuse all
these resources under the same accounting.
