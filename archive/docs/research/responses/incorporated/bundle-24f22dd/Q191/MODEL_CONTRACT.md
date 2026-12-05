# Q191 construction contract, version 1

This contract and the compiler are fixed before independent source selection.
No reader query is an input to either compiler.

## Exact source

Input JSON has `kind: abelian-presentation`, a nonempty list of distinct
`generators`, and `relations`, a list of integer column vectors of the same
length. These designate exactly `Z^n / R Z^m` in the category of abelian groups.
They are not a list of experimentally observed laws of another hidden group.
An optional Boolean `word_metric` requests the marked Cayley graph metric.
The input supplies neither coordinates nor periods nor seam identifications.

The compiler returns integer certificates `U R V = D`, integer inverses for
U and V, nonnegative Smith periods (zero means a free axis), and generator
displacements. Integer ticks with equal residues are exactly the same native
point. Period-one axes are omitted from display and restored as zero on readback.
Addition, negation, equality, and all finite generator walks are promised.
The optional graph has a unit edge for each signed generator at every tick.
Crossings of drawn edge curves do not create incidence.

## Observation source

The underlying specimen is one fixed function on [0,1] with a global certified
Lipschitz bound L >= 0. The direct `compile-band` input has
`kind: lipschitz-observations`, rational `L`, and sample triples `[x,lower,upper]`.
Both endpoints are observed. `self_map: true` additionally promises range [0,1].
The output is the exact pointwise feasible polygon band, computed from all
sample cones, and its midpoint polygon. The band is not a set of independently
choosable values at different inputs.

Evaluation, interval integration, and interval maximum have exact feasible
ranges over the observation-compatible class. For a self-map, every later
rational initial point and finite iteration count can be explored by cobweb
iteration on the same midpoint polygon. The certified error satisfies
e_(k+1) = min(1, L e_k + epsilon), e_0=0, where epsilon is half the maximum band
width. This is an enclosure, not an exact feasible-orbit set.

The reusable refinement schedule samples the whole dyadic mesh, not a selected
orbit. Old abscissa i/2^m is the identical rational point 2i/2^(m+1).
All old constraints are retained. Exact reusable samples cost 2^m+1 through
level m. The demonstration acquisition adapter takes a complete rational
piecewise-linear source; checking knot order, range, and every slope proves its
global bound before any sampling. Only its sample answers pass into the model.
The theorem also applies to other certified Lipschitz observation interfaces.

## Resources and readings

The exact semantics use integer or rational arithmetic. Coordinates converted
to pixels only position marks. Physical pixel overlap is never an equality
certificate. A native tick has an exact address; the display identifies tokens
only when all their native addresses agree.

Finite display and memory budgets may prevent expansion of a large graph or
meeting a requested accuracy. They return a resource-limit result rather than
an invented mathematical answer. Infinite groups have finite geometric rules
and finitely addressable queried points, not a finite simultaneous picture of
all points. No time, space, or human-performance improvement is promised over
the best direct symbolic method.

The offline viewer reveals already acquired refinement stages. Every stored
observation is charged at acquisition, even while its mark is hidden in a coarse
view. It does not claim that revealing stored data buys a new observation.

## Independent test sequence

1. Freeze this contract, the compiler, and the independent checker by SHA-256.
2. An independent designer supplies a fresh admissible source without queries.
3. Compile and freeze its model by SHA-256.
4. A different reader selects previously unasked points, words, comparisons,
   paths, or tolerances, then uses only compiled geometry for the readings.
5. Check relation coefficients or a separating residue for group claims, and
   exact polygon computations plus convergence bounds for approximation claims.
6. Report implementation and certificate checks separately from human usability;
   an agent reading is not a human usability experiment.
