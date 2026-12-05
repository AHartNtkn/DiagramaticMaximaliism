# Independently selected native subject: three-point ultrametrics

This selection was made after reading `../METHOD-FREEZE.md` with SHA-256
`0adf095d65081a8ddc5a5c15b5d9ce120793a10d03b7320a24e445d1922b6fd9`.
No compiler output, proposed diagram family, chart decomposition, or coordinate
correspondence was consulted. This file fixes the native mathematics and two
uses before the parent compiles either JSON input.

## Published definition and finite specialization

Source: C. Perez-Garcia and W. H. Schikhof, *Locally Convex Spaces over
Non-Archimedean Valued Fields*, Cambridge University Press, Chapter 1,
Definition 1.1.1, pp. 1–2:
<https://assets.cambridge.org/97805211/92439/excerpt/9780521192439_excerpt.pdf>.
An ultrametric is a metric satisfying

    d(x,z) <= max(d(x,y), d(y,z))

for every three points. The following finite specialization is the subject
chosen for this experiment; it is not attributed to the book.

The point set is exactly `{A,B,C}`. Points remain labelled: an exchange of A
and B changes which ordered pair a distance describes and does not identify
two distance functions. The native data are three distances

    d_AB = d(A,B), d_AC = d(A,C), d_BC = d(B,C),

each chosen from `{1,2,3}`. Define `d(P,P)=0` and `d(Q,P)=d(P,Q)`. Positive
definiteness and symmetry therefore follow from this encoding. Impose the
strong triangle inequality for every ordered triple of points. Repeated-point
triples impose no further restriction. The distinct-point triples reduce to

    d_AB <= max(d_AC,d_BC)
    d_AC <= max(d_AB,d_BC)
    d_BC <= max(d_AB,d_AC).

The distinguished metric has `(d_AB,d_AC,d_BC)=(2,3,3)`.

## Native uses

1. **Simultaneous replacement** (`ultrametric-replacement.json`). Any of the
   three distances may be replaced, with all replacements taking effect
   together, provided the resulting distance function is an ultrametric with
   distances in `{1,2,3}`. This use does not require a route through metrics
   differing in one distance.
2. **One-distance steps** (`ultrametric-steps.json`). An elementary step replaces
   exactly one of `d_AB`, `d_AC`, `d_BC` by a different member of `{1,2,3}`;
   both its starting and ending distance functions must be ultrametrics.
   A replacement need not be by an adjacent numeric value. The permitted
   alternatives are the metrics reachable from `(2,3,3)` by finitely many such
   steps, including zero steps. Both directions of every permitted step are
   supplied explicitly. No actual earlier sequence of edits is given.

The second use is a precise editing discipline imposed by this brief. It is
not claimed to follow from the ultrametric axioms or from the published source.

## Translation judgments

- The three unordered pairs of distinct labelled points supply the three
  native coordinates. They are independent stored numerical entries before
  legality is imposed; they are not proposed picture axes.
- Each integer is encoded by its decimal string because the frozen schema
  requires string values. Numerical inequalities are evaluated before the
  relation is serialized. The displayed value order is `1,2,3`.
- The conjunction of the three strong triangle inequalities is serialized
  as one extensional relation on `(d_AB,d_AC,d_BC)`. Combining these three
  inequalities loses no legal assignment and does not prescribe how to draw
  the relation.
- The allowed rows are generated in lexicographic numeric order. This is
  an input serialization convention, not a geometric or semantic condition.
- The step table enumerates every ordered pair of legal distance functions
  differing in exactly one native coordinate. It supplies native permission,
  not a guessed implication from legality.
- The experimental device settings are `max_scope=2` and
  `allow_witness_ids=true`, both as defined by the already frozen method.
  No charts, factor partition, witness identifiers, or chart links appear in
  either source JSON.

## Native reading challenges

These questions concern distance functions and edit permission. They are not
assigned to particular pictures.

1. Under each use, which distance functions have `d(A,B)=1`? After additionally
   prescribing `d(A,C)=2`, which completions remain? What changes if the second
   prescription is removed?
2. Can one ultrametric simultaneously have `d(A,B)=1`, `d(A,C)=2`, and
   `d(B,C)=3`? If not, exhibit the failed native inequality, even if partial
   distance prescriptions can separately be completed.
3. Select the distance function `(3,1,3)`. Which labelled pair has distance 1,
   which distances differ from the distinguished metric, and is there a
   permitted sequence of one-distance steps from the distinguished metric?
   Every subsequent reading must concern this same distance function.
4. Is `(1,2,2)` a legal ultrametric? Is replacement of `(2,3,3)` by `(1,2,2)`
   permitted under each use? If one-distance steps cannot do it, prove that
   no longer permitted route can do it either.
5. Which simultaneous distance changes are indivisible when going from
   `(2,3,3)` to `(1,2,2)` without using any coordinate values other than its
   initial and final values? Does that derived fact license an elementary
   step under the one-distance discipline?

Independent native enumeration, proofs, and executable verification will be
recorded separately after these inputs have been hashed.
