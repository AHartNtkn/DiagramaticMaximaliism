# Independent mathematical checker

Run `python checker.py specification.json report.json`. Exit status is `0` exactly when the report is accepted, `1` for a rejected specification/report, and `2` for incorrect CLI usage. The printed JSON has `accepted` and `errors` fields. Python callers use `verify(specification, report)`, which returns a list of errors; the empty list means acceptance.

The checker imports only Python standard-library modules. It imports neither `engine.py` nor `geometry.py`, invokes neither producer, and does not trust a producer's partition, LP formulation, distance, objective, or reported witness value. It verifies mathematical assertions. There are no hashes, frozen manifests, or byte-reproduction requirements. Equivalent rational strings are accepted.

## Exact arithmetic and report coverage

Every numeric probability, coefficient, margin, distance, radius, scale, or LP multiplier must be a JSON integer or an integer/rational string. The checker rejects floating-point values recursively and rejects booleans in numeric positions. Rational parsing accepts signed integers and signed integer fractions, with nonzero denominators; it does not accept decimal or scientific-notation strings. Counts and indices require JSON integers. Boolean claims require JSON booleans.

Every expected mathematical section and field must be present, and unrecognized fields are rejected. Optional input `name` and `description` strings are metadata and need not be echoed. Names affect only indexing and matching; there is no branch on domain names, state names, action names, or probe names. Partitions are compared as equivalence relations rather than by block order. Valid witness choices need not agree with the producer's preferred witness. A malformed section yields an error rather than acceptance; when the envelope is well formed, the checker checks all supplied mathematical sections independently.

## Finite stochastic and relational semantics

The checker reconstructs each input kernel and checks nonnegativity and exact row sum one. In relational mode it validates each destination set, including empty sets. It derives original view fibres from the view labels.

For a transition and a view, the checker computes its own coarsest stable refinement by repeated exact signatures. A stochastic signature lists the mass assigned to each current block. A relational signature lists which current blocks the successor set meets. It independently computes the simultaneous refinement for all transitions, checks every reported strict refinement stage, checks the original-view counterexample, and checks every quotient row against every state in its source block. Thus quotient commutation is checked directly, and leastness is checked by recomputing the canonical refinement sequence.

For epistemic protocols:

- `E0` is equality of initial observations.
- `E1` is equality of the initial observation and the set of labels reachable by zero or more base actions. The checker computes reflexive graph reachability.
- Support `E2` and `E3` are computed using paired subset automata. From singleton state sets, each action/observation letter advances both sets and filters destinations by the observation. A word separates exactly when one resulting set is empty and the other is not. At most `4**n` paired subsets exist for `n` states, so this is an exact finite decision procedure without a word-length cutoff.
- Distributional `E2` and `E3` are computed using an invariant row space for each state pair. After checking initial observations, start at the difference of the two Dirac row vectors. Repeatedly multiply independent rows by each observation-filtered transition matrix. Equality holds exactly when every generated row has sum zero. The span has dimension at most `n`, so this process terminates. The producer uses a column-space trace basis; the verifier's partition decision uses this separate row-space computation.

Every claimed separating word is replayed from both declared states with exact arithmetic. The report must provide one separator for every unordered pair in different partition classes. For exact-distribution reports, every supplied basis vector is also checked against its declared word, linear independence is checked, and its span must include the initial-observation indicators and be invariant under every operator `D_o K_a`. This verifies that the reported basis proves equivalence for all words. Task decidability is checked by constancy of each task label on every verified partition block.

## LP optimality and infeasibility

The checker reconstructs kernel repair equations from the original kernel, original view, requested linear laws, stationary distribution, support restriction, and retraction set. It separately reconstructs stochastic-channel equations `R V = V r`. It compares the reported LP coefficients to these reconstructed equations before reading the certificate. A certificate for an unrelated LP therefore cannot establish a repair claim.

The LP convention is

`min c*x, subject to A*x <= b, E*x = f, x >= 0`.

For an optimality certificate, the checker verifies primal feasibility, `lambda >= 0`,

`c + A^T*lambda + E^T*eta >= 0`,

and the exact equality

`c*x = -b*lambda - f*eta = reported_value`.

These inequalities prove that the feasible primal attains a global lower bound. The checker does not solve the optimization problem again. It additionally checks that the returned kernel equals the primal matrix variables, commutes with the original view, and has entrywise L1 change equal to the certified objective.

For infeasibility, it verifies `lambda >= 0`,

`A^T*lambda + E^T*eta >= 0`,

and `b*lambda + f*eta < 0`. Any feasible nonnegative vector would contradict these inequalities, so this is a complete algebraic Farkas certificate. Bounded kernel/channel programs cannot report an unbounded status.

The checker re-evaluates whether the unchanged original kernel satisfies the additional requested laws. It checks enrichment/kernel candidate costs and excludes law-infeasible candidates from Pareto comparison. Every claimed nondominated candidate is checked against every other feasible candidate in this finite family.

## Distributional law catalogues

For every declared distribution, the checker verifies nonnegativity and total mass one. It independently evaluates each summary functional and each law functional. It reconstructs summary fibres, checks whether law truth descends through the summary quotient, and verifies every non-descent witness as two catalog indices with identical summary vectors and opposite law truth values.

Every supplied local or external repair is checked as a stochastic retraction onto the law's true indices: every row assigns mass only to true indices, and each true index is fixed by its Dirac row. Tier classification is relative to these declared finite distributions and supplied repair protocols. The mandatory fields `tier_scope: "finite_catalog_declared_protocols"` and `locality_verified: false` state the exact scope: a protocol's classification as local is supplied by the caller; neither syntactic locality nor absence of lookup tables is proved. It is not a synthesis result for arbitrary continuous distributions or arbitrary repair languages.

## Continuous box geometry

The geometric verifier is exact on finite unions of bounded rational axis-aligned boxes with individually open or closed endpoints. It independently computes interval gaps, box distance infima, union minima, and attainment.

For `linf`, only coordinates attaining the largest coordinate gap must attain their own minimum; open endpoints on a smaller-gap coordinate need not prevent global attainment. For `l2_squared`, every coordinate minimum must be attained. For a finite union, a minimum is attained exactly when at least one minimizing box pair attains it. Empty-set comparisons have infinite margin.

A closed-ball violation exists exactly when the infimum is below the specified tolerance, or equals it and is attained. The checker applies this distinction at zero tolerance, at the requested tolerance, and at the total-binary separation threshold. The numerical safe-radius supremum alone does not determine endpoint safety.

Every cue violation gives an actual cue point and an actual negative point; both membership assertions and their distance are checked. Every binary obstruction gives a positive source, a negative source, and one observation reachable within the permitted noise from both. For a fragility certificate, the checker verifies a common closure limit and member anchors. The declared affine approach to that common limit stays in the asserted boxes for all positive interpolation parameters and gives distance `anchor_distance/(n+1)**power`; the power is one for L-infinity and two for squared Euclidean distance.

The producer computes box subtraction by successive slabs. The checker instead uses an endpoint-grid arrangement: each coordinate is partitioned into singleton endpoints and open intervals between consecutive endpoints. Region membership is constant on every product cell. It checks inclusion and equality by testing one rational point in every such cell. This detects omitted faces and singleton gaps, and it independently verifies exact L-infinity erosion as the transformed cue minus the union of closed-ball neighborhoods of negative boxes. This finite procedure can grow exponentially with dimension; it has no approximation or sampling cutoff.

For uniform rescaling, the checker reconstructs the source envelope and each viewport/source width ratio, verifies the supremum scale and endpoint attainment, and checks the declared centered translation. It verifies the entire transformed display fits the viewport, including the original cue before erosion. It also verifies the separate viewport-diameter obstruction: when both truth labels must be retained and viewport diameter is at most twice the L-infinity radius, or squared viewport diameter is at most four times the squared Euclidean radius, no placement in that viewport admits a total correct robust binary decoder.

Each finite repair candidate is checked against its declared transformation and mathematical rule. Whole-record coverage is computed by exact region inclusion or opposite-label distance; it is not estimated from box midpoints. Complexity counts are derived from the actual listed predicates, visual labels, and affine parameters. The checker then recomputes dominance over exactly the declared finite candidate family. It does not claim an optimum over all encodings, all affine maps, all box decompositions, or all continuous decision rules.

## Scope and tests

The verifier decides the supported finite transition, finite law-catalogue, and finite rational-box assertions exactly. It is not a continuous-state stochastic reachability solver. It does not establish general probabilistic-program equivalence, nonlinear law synthesis, arbitrary geometric semialgebraic optimization, or axis-box expressibility of Euclidean-ball erosion.

`test_checker.py` exercises independent arithmetic, language semantics, finite-span equivalence, refinement, LP primal/dual and Farkas equations, endpoint attainment, and endpoint-grid inclusion. `test_suite.py` checks complete producer reports on the project's probe and property tests. These are mathematical tests; no checksum or forgery suite is used.
