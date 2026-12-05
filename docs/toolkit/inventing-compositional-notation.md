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

## When a part expresses a joint constraint

Several observations can constrain one another without any observation being a prerequisite of another. For a native relation over a finite prime field, test whether the permitted tuples form an affine subspace or its translate. From its difference space compute all linear equations valid on the table. A **circuit** is such an equation with minimal nonempty coefficient support. Projecting onto those coordinates gives exactly the allowed assignments for that circuit. Choose independent circuits spanning all the equations. Enforcing just these local constraints reconstructs the original relation. Competing choices of basis can expose different groupings. The program enumerates them and minimizes the total number of incidences between variables and chosen constraints.

This construction assumes that authors can make independent copies, rename coordinates, require explicitly identified coordinates to agree and hide coordinates existentially. The resulting drawing convention gives each constraint a cell with named attachment positions. A larger drawing can become a single cell. Hiding private variables yields its boundary relation. Counting private assignments additionally needs the multiplicity of each feasible boundary value; for a nonempty affine relation this is the same power of the field order at every such value. If another author must later read a specified private quantity, preserve enough additional coordinates to reconstruct it. A cell's ports, equations, multiplicity and any extra retained coordinates describe different commitments.

Try the table whose four observations are called `red`, `blue`, `sum` and `repeat`. Its only inputs are names, a field order and 25 permitted tuples. The program discovers two local types: equality of two values and a three-value sum equal to one modulo five. There are three circuit bases, two tied for the smallest incidence count. The first author uses the three-value type twice, sharing two private variables and exposing the two outer values. The second author receives this completed part and composes two copies:

~~~sh
python3 tools/affine_parts/build.py discover tools/affine_parts/mod-five.json --out-dir /tmp/mod-five
python3 tools/affine_parts/build.py assemble /tmp/mod-five/public-kit.json tools/affine_parts/pair.json --out-dir /tmp/pair-part
python3 tools/affine_parts/build.py assemble /tmp/pair-part/macro-kit.json tools/affine_parts/chain.json --out-dir /tmp/double-part
~~~

The first part enforces `left + u + v = right + u + v = 1`, so its two outer values agree. Each of their five possible common values has five private realizations. A direct equality cell permits the same outer assignments, with one realization per value. The two-cell continuation gives a concrete substitution test: two independently instantiated promoted parts admit 25 private realizations for each equal endpoint pair. Two direct equality cells give one. To preserve later readings of both `u` and `v`, add `"preserve_probes": ["u", "v"]` to the first author's input. One additional field value suffices and is necessary: keeping `u` gives `v = 1 − left − u`; without another value all five private choices are still possible. [Native table](../../tools/affine_parts/mod-five.json) · [First author’s construction](../../tools/affine_parts/pair.json) · [Second author’s continuation](../../tools/affine_parts/chain.json) · [Resulting drawing](../../tools/affine_parts/joined.svg)

For another source, supply `prime`, distinct observation `names`, and complete allowed `rows` of residues. Optional `allowed_pins` lists native fixed-value operations. Read the inferred local equations and their parameter order in `public-kit.json`. In an authored file, each entry of `parts` names a type and the native variables filling its arguments. Distinct instances have fresh private identities. Open `authored.svg` and inspect `native-readback.json` and `promoted.json` to check the picture and exported obligations.

The minimum applies to incidence count among equation bases using the supplied observation coordinates. Introducing a new hidden variable, choosing a different physical meaning for contact, or finding the best boundary for a future use lies outside that optimum. Discovery and explicit tuple readback can be exponential. [Factor derivation and substitution proof](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q189/Q189R2-resolution.md)
