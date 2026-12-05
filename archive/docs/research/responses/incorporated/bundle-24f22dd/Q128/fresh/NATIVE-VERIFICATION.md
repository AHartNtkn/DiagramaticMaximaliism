# Native verification after the selection commit

Run from the deliverable root:

```bash
python fresh/verify_native.py
```

The script independently checks all 27 assignments by forming each complete
3-by-3 distance matrix and evaluating the metric axioms and strong triangle
inequality on every ordered triple of labelled points. It does not import the
source generator or diagram compiler. It compares these native results with
the committed extensional law and with every supplied directed step, checks
the input hashes, and records all 64 coordinate-pin contexts under each use
in `native-verification.json`.

The published axiom used here is Definition 1.1.1, pp. 1–2, in
[Perez-Garcia and Schikhof's Cambridge book excerpt](https://assets.cambridge.org/97805211/92439/excerpt/9780521192439_excerpt.pdf).
The following finite arguments are supplied and checked for this experiment.

## Exact legal distance functions

For a triple `(a,b,c)`, the strong triangle inequalities hold if and only if
at least two of the three distances equal `max(a,b,c)`. If exactly one distance
has that maximum, its strong triangle inequality fails. Conversely, if at
least two distances equal the maximum, each distance is at most the maximum
of the other two.

The complete native solution set, in `(d_AB,d_AC,d_BC)` order, is

    111, 122, 133, 212, 221, 222, 233, 313, 323, 331, 332, 333.

For a fixed maximum `m`, there is one constant triple `(m,m,m)` and
`3(m-1)` choices with exactly one smaller distance. Thus maxima 1, 2, and 3
have respectively 1, 4, and 7 distance functions: 12 in total.

## Why the use variant changes the alternatives

One permitted step changes exactly one distance. A legal triple with maximum
`m` has at least two distances equal to `m`. At least one unchanged distance
therefore still equals `m`, so a one-distance change cannot lower the maximum.
Raising the changed distance above `m` would make it the unique maximum and
violate its strong triangle inequality. Every permitted step preserves the
diameter.

Every legal triple with diameter `m` reaches `(m,m,m)` by at most one legal
one-distance step: increase its sole smaller distance to `m`, if there is
one. Consequently two legal distance functions are connected by the permitted
steps exactly when their diameters are equal. From focus `233`, the reachable
set is exactly

    133, 233, 313, 323, 331, 332, 333.

The full step table has 24 directed steps. For each choice of the smaller
distance's coordinate, the values `1,...,m` give a complete directed graph
with `m(m-1)` steps; the three such graphs meet at `(m,m,m)` and have no common
edge. Summing `3m(m-1)` over `m=1,2,3` gives 24. The step table's bidirectionality
does not supply any actual past edit history.

## Answers to the committed native reading challenges

1. Prescribing `d(A,B)=1` gives `111,122,133` under simultaneous replacement,
   and only `133` under one-distance steps from `233`. Also prescribing
   `d(A,C)=2` leaves `122` for replacement and no reachable metric for steps.
   Removing the second prescription restores those preceding sets.
2. `123` fails because `d(B,C)=3 > max(d(B,A),d(A,C))=2`. Its first two
   prescribed distances extend to `122`; its first and third extend to `133`;
   its second and third extend to `323`. These are three distinct distance
   functions. Their separate existence does not give one distance function
   realizing all three prescriptions.
3. For `313`, the pair `{A,C}` has distance 1, while both pairs involving B
   have distance 3. Relative to focus `233`, `d(A,B)` changes from 2 to 3,
   `d(A,C)` changes from 3 to 1, and `d(B,C)` remains 3. The permitted route
   `233 -> 333 -> 313` checks every intermediate native distance function.
4. `122` is a legal ultrametric and a permitted simultaneous replacement.
   It is not reachable by one-distance steps from `233`, since its diameter
   is 2 while every metric on such a route has diameter 3. This excludes
   every finite route, not just one proposed route.
5. The legal triples using only each coordinate's initial or final value
   between `233` and `122` are exactly `233,133,222,122`. Thus either native
   argument works: `233 -> 133 -> 122`, or `233 -> 222 -> 122`. In each, changing
   `d(A,C)` and `d(B,C)` from 3 to 2 must be simultaneous: either intervening
   one-distance change gives a unique maximum 3 and fails. That two-distance
   patch is legal for the replacement use. It is not an elementary step in
   the one-distance use, whose permission requires exactly one changed
   distance.

## Independence and limits of this evidence

The source selection and its committed input tables supply no charts, no
coordinate factor partition, no witness identifiers, no diagram links, and no
completed family. The native question list specifies distance-completion and
editing uses without assigning those questions to figures. The compiler is
responsible for deciding the depiction family under the previously frozen
language and purpose. This verification establishes native correctness of the
finite test; it does not by itself verify a figure or the compiler's stopping
certificate.
