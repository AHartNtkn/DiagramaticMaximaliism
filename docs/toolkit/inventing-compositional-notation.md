# Derive and compose prerequisite drawings

A finite bounded distributive lattice describes states by their operations of join and meet. A designer can recover the parts that express all its states without naming any graphic pieces. Keep each nonzero state that cannot be written as the join of two strictly smaller states. Draw these states as distinct marks, ordered by native implication. An arrow runs from a prerequisite to its immediate dependent. A legal selection includes all predecessors of every selected mark. Every native state corresponds to exactly one such selection. Its selected elements have that native state as their join. An alternative input is a family of permitted subsets of named observations containing the empty and full sets, closed under unions and intersections and distinguishing every pair of names. An arrow path from A to B then means every permitted subset containing B contains A.

## Build with another author

Run these commands from the repository root. The first source gives only lattice tables and the names of the shared tests. The second author supplies local prerequisite strokes. Both parties expose `warp` and `set`.

~~~sh
python3 tools/prerequisite_notation/build.py build tools/prerequisite_notation/weaving.json /tmp/loom
python3 tools/prerequisite_notation/build.py build tools/prerequisite_notation/finishing.json /tmp/finish
python3 tools/prerequisite_notation/build.py join /tmp/loom/construction.json /tmp/finish/construction.json /tmp/joined
~~~

The first drawing has the chain `warp → woven → set`. The second has `warp → inspect → set`. Follow the two routes in the combined drawing. Either intermediate mark can be selected alone after `warp`; selecting `set` requires both. There are six complete states. The join command matches only the explicitly exposed identities, checks the order induced on both boundaries, and generates a fresh SVG and a structured record of the result. Private names must be distinct. A person can author a fragment by providing names and directed pairs in the second example’s format. Structured exports can be reopened. [Lattice tables](../../tools/prerequisite_notation/weaving.json) · [Independent author's fragment](../../tools/prerequisite_notation/finishing.json) · [Joined drawing](../../tools/prerequisite_notation/joined.svg)

For a different lattice supply distinct `elements` in table order, complete square `join` and `meet` tables of native names, and the `bottom` and `top` names. For a state family supply `events` and `states`. For an already authored fragment supply `events` and `edges`. The optional `boundary` lists exposed event names, which must agree on both sides of a join. For a lattice they must be among its derived join-irreducibles. Omitting the boundary exposes every derived event. Every export includes the covers and feasible named states. Enumeration can take exponential time. A lattice export also identifies the exact mark selection for each named native element. [Build and join commands](../../tools/prerequisite_notation/build.py)

## What can be substituted?

Expose every order relation between shared tests, including paths through private marks. The join is lawful for distinct tests precisely when the union of the boundary orders is acyclic. A cycle forces some supposedly distinguishable tests always to occur together. Reversing `warp → set` in either author's boundary supplies a separating context.

Replacing the first fragment by the single arrow `warp → set` keeps the decisions that the second author can make on their own marks. It reduces the number of full states from six to four. Boundary-order equality preserves the exposed behavior. If the reader requires the number of private completions, each exposed state needs its multiplicity. For full native equality the internal orders must be isomorphic with the exposed identities fixed.

The mathematics derives the pieces, their prerequisite relation and the boundary information. The author chooses how implications are drawn and whether a join may move existing marks. This implementation uses upward arrows and may reposition parts when joining. A fixed-page version can instead retain local placements and use explicit identity references and an acyclicity guard. The graphic policies have distinct costs. [Derivation, substitution theorem and fixed-page alternative](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q189/Q189-resolution.md)
