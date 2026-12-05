# Prepared controls: scope and proofs

These controls are fixed before the heldout native packets are authored.
`controls.py` is excluded from the blind runtime planner's permitted files.
Its witness-site constructor is a supplied interpretation, not a blind
invention result. No mathematical heldout packet is written by this module
or its selfcheck.

## Native scope

The controls use `Native` from `native.py`: a nonempty finite assignment
domain, two to four predicates with ASCII identifier names of at most sixteen characters, and conjunction queries on subsets of
those names. Native truth is evaluated from the predicate expressions.
Neither the title nor the mathematical subject is inspected by a decision.

The primary interface has at most sixteen assignments. All nonempty queries
are checked; the controls additionally check the empty conjunction, which
is true because the assignment domain is nonempty.

## Single-interval reuse obstruction

The prepared convention assigns one bounded real interval to each native
item. A query is true when its common intersection is nonempty. For the
strict convention, intervals are open; equivalently, the corresponding
closed segments must have a common segment of positive length.

The control searches for a native subfamily with every singleton and pair
satisfiable but an unsatisfiable conjunction. If it finds one, it supplies
a native witness for each singleton and pair and an exhaustive native
refutation of the full conjunction.

To verify the geometric obstruction, write closed intervals as
\([l_i,u_i]\), and let \(L=\max_i l_i\) and \(U=\min_i u_i\). Choose
indices attaining these extrema. If the indices coincide, nonemptiness of
that interval gives \(L\le U\). Otherwise the corresponding pair's
nonempty intersection gives \(L\le U\). Thus every interval contains
\(L\). For open intervals the same argument gives \(L<U\), and their
common midpoint is a witness. No choices of lengths or positions can
realize the certified native subfamily under this convention.

The return value `no_obstruction_found` makes no positive realization or
transfer claim. This control checks one sufficient obstruction only.

## Strong road control

The initial road state lists every native assignment index. Applying an
item removes precisely the indices whose native assignment falsifies it.
The displayed path applies the requested items in their native declaration
order. Every state lists all surviving indices, and the SVG includes their
full assignment legend and the native predicate expressions.

After zero items, the survivor list is exactly the witness set of the
empty conjunction. If a survivor list is exactly the witnesses of a
prefix, filtering it by the next item gives exactly the witnesses of the
extended prefix. Induction proves every state label and the final answer.
A surviving index names a native witness. An empty final list proves that
every native assignment was removed by a predicate it falsifies.

This control fully solves the finite native conjunction problem. Its
prepared path reading does not select another geometric relation or
medium. `road_control` verifies all subset queries; `render_road_svg`
draws the requested query's complete prefix path without a printed
yes/no conclusion.

## Separately prepared witness-site fallback

Let \(P\) be the finite set of item names, and let \(K\subseteq 2^P\)
be the satisfiable subfamilies. Then \(K\) is downward closed and
\(\varnothing\in K\). Its inclusion-maximal members form a nonempty
antichain \(\mathcal F\). Every member of \(K\) extends to a member
of \(\mathcal F\).

Choose one native witness \(w_F\) for each \(F\in\mathcal F\).
It satisfies exactly the named predicates in \(F\): if it satisfied a
further named predicate, \(F\) would not be maximal.

Assign distinct, mutually disjoint sites \(S_F\) to the facets. For
item \(p\), draw the union

\[
V_p=\bigcup_{F\in\mathcal F,\ p\in F}S_F.
\]

For every nonempty query \(Q\subseteq P\), disjointness of the sites
gives

\[
\bigcap_{p\in Q}V_p
=\bigcup_{F\in\mathcal F,\ Q\subseteq F}S_F.
\]

The right side is nonempty exactly when \(Q\in K\). The implementation
uses either singleton points and the reader `dimension >= 0`, or
horizontal segments and the reader `dimension >= 1`. A common site
identifies a facet witness through the returned native site legend. The
empty graphical query uses the entire plane, matching the true empty
native conjunction.

For \(k\) facet sites, their centres have coordinates
\((2i-(k-1),0)\), for \(0\le i<k\). A segment extends one quarter
unit in each horizontal direction. Distinct sites remain disjoint.

### Bounds within the committed scene budget

For an antichain of subsets of an \(n\)-element set, count permutations
in which a given member \(F\) is the set of the first \(|F|\) entries.
There are \(|F|!(n-|F|)!\) such permutations. A permutation cannot
have two distinct antichain members as its initial sets, because its
initial sets are linearly ordered by inclusion. Dividing by \(n!\)
gives

\[
\sum_{F\in\mathcal F}\binom n{|F|}^{-1}\le1.
\]

For four items, this implies at most six facets and

\[
\sum_{F\in\mathcal F}|F|
\le\max_{0\le j\le4}j\binom4j=12.
\]

Facets incident to a fixed item remain an antichain after that item is
deleted. They are subsets of at most three remaining items, so there
are at most three of them. Thus the fallback uses at most twelve
primitive incidences in total and at most three pieces per owner.
With at most six sites, centre coordinates range from -5 to 5 and
segment endpoints range from -21/4 to 21/4. All coordinates meet the
committed magnitude and numerator/denominator limits.

This is an existence guarantee for the prepared fallback and the scene
language. It is not a guarantee that a learned planner with a fixed
repair budget discovers a useful figure.

## Generic selfcheck

Run `python3 controls.py selfcheck`. It exhaustively enumerates antichains
on two, three and four abstract item positions. Each nonempty antichain
is transiently encoded as a finite predicate system indexed by its
facets. This is a systematic verification family, not a chosen
mathematical subject or a saved heldout packet.

The checked aggregate counts are:

- 191 abstract families.
- 2,844 native and road readings, including empty queries.
- 5,688 exact geometric readings across point and segment variants.
- 55 interval obstructions and 136 `no_obstruction_found` results.

The enumeration also examines all 65,536 candidate families of subsets
on four positions and finds 168 antichains, including the empty family.
The maximum facet, total-incidence and per-item-incidence counts are
6, 12 and 3. `controls_selfcheck.json` records the counts and successful
assertions. The geometric checks use the separately implemented exact
reader in `visual.py` and geometry in `geometry.py`.

Coincident ink in this fallback can require its explicit site/owner legend
for a human reading. The existence proof asserts exact set denotation,
not a perceptual advantage or an independently invented target medium.
