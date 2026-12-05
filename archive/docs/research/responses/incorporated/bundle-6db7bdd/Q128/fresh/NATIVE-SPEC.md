# Fresh native brief: capped path scores on a directed network

## Selection and source boundary

This subject was selected after the final Q128-04 method and generic compiler
were sealed. The primary published definitions are shortest path scoring by
minimum of edge-cost sums, and minimax path scoring by minimum of the largest
edge cost on each path. Fita Sanmartín, Damrich and Hamprecht (2022), Sections
2.2–2.3, Table 2 and the minimax subsection, give these definitions in the
algebraic path framework. Mohri (2002), introduction and Definition 1, gives
the corresponding semiring formulation and explicitly treats directed
acyclic graphs. Bibliographic records and exact URLs are in `sources.json`.

The finite quotient, particular five-edge graph, initial costs, choice of
recurrence, and intervention permission below are this selector's authored
specialization. They are not claimed to be a worked example from either
paper. Neither source supplies the derived unary responses or editing groups
to be constructed in this experiment.

## Native values and records

There are four graph vertices, `s`, `u`, `v`, `t`, and five distinct directed
edge-cost records:

| Record ID | Directed edge |
| --- | --- |
| `su` | s → u |
| `ut` | u → t |
| `sv` | s → v |
| `vt` | v → t |
| `uv` | u → v |

Every listed edge exists for every legal assignment. Costs are nonnegative
integers observed through the exact quotient

\[
q(n)=\begin{cases}0&n=0,\\1&n=1,\\2+&n\ge2.\end{cases}
\]

The finite native sort is `score`, in the fixed order `["0","1","2+"]`.
The label `2+` denotes a category, not the exact integer 2, infinity, an absent
edge, a truth value, or a hidden state. A native state assigns one category
to each of the five fixed edge IDs. All 3^5 = 243 assignments are legal.
For a category assignment, every choice of integer costs in those categories
has the same capped whole score under either scoring law below. Thus the
finite calculation does not require selecting unreported exact edge costs.

Initially every edge-cost record has value `1`. This unit-cost initial state
was chosen without running the generic compiler or measuring any response
group. The directed topology was chosen as a small acyclic network with two
direct branches and one directed cross-edge. It is not a selected query.

The native intervention permission is `uniform_equal_inputs`: a later
reader may assign one category simultaneously to any nonempty set of
equal-valued edge records. All records are independently editable. Equality
of their present values is not identity of records and does not establish
that their costs have one historical origin. The native input specifies no
particular set, replacement, target, focus record, or grouping.

## Base law: shortest total cost, capped at two

Write the ordered categories numerically as 0, 1, 2 only for the following
operation definitions. The native operation `choose(x,y)` returns the lower
category. The native operation `along(x,y)` returns category min(2,x+y).
These are total operations; each input JSON records all nine ordered input
pairs for each operation. The native output is

\[
q\!\left(\min_{P:s\leadsto t}\sum_{e\in P} c_e\right).
\]

Only the scalar score is requested; the native output does not assert a
unique best route or retain a route witness. The edge IDs and graph remain
available as the native data that an edit changes.

There are exactly three directed s-to-t routes: s-u-t, s-v-t, and s-u-v-t.
The base circuit evaluates their minimum through a vertex recurrence:

\[
\begin{aligned}
z_{uv}&=\operatorname{along}(su,uv),\\
z_v&=\operatorname{choose}(sv,z_{uv}),\\
z_{ut}&=\operatorname{along}(su,ut),\\
z_{vt}&=\operatorname{along}(z_v,vt),\\
z_t&=\operatorname{choose}(z_{ut},z_{vt}).
\end{aligned}
\]

The two references to `su` bind the same editable edge record. They are not
two independent copies. Intermediate node IDs name scalar computations;
they are not extra editable edge records.

The quotient is exact because, for nonnegative integers x and y,
q(min(x,y)) = choose(q(x),q(y)) and q(x+y) = along(q(x),q(y)). The first
identity follows from monotonicity of q. For the second, if either argument
is at least two, both sides are `2+`; otherwise both arguments are 0 or 1
and the four cases agree. Composition of these identities proves the path
score assertion for every integer realization of every native assignment.
In particular, the finite operations do not approximate the capped answer.

## Presentation change: expand the route expression

`capped-paths-expanded.json` preserves the sort, operation tables, five edge
IDs, initial assignment, and intervention permission. It computes

\[
\operatorname{choose}\bigl(
 \operatorname{choose}(\operatorname{along}(su,ut),
                       \operatorname{along}(sv,vt)),
 \operatorname{along}(\operatorname{along}(su,uv),vt)\bigr).
\]

The expanded calculation has six operation nodes instead of five. References
to `su` and `vt` still bind their original edge IDs. No edge is duplicated.
The graph's three native routes explain the rewrite; this is not a supplied
grouping for uniform intervention.

For either law in this brief, along(min(x,y),z) =
min(along(x,z),along(y,z)). The order-preserving map x ↦ along(x,z)
preserves a two-element minimum on this chain. Associativity of minimum
then proves equality of the recurrence and expansion for every assignment.
The independent verifier will also enumerate all 243 assignments. Agreement
at the initial state alone is not the presentation certificate.

## Changed law and intention: minimize the worst edge cost

`capped-paths-minimax.json` retains exactly the same graph, edge IDs, category
meanings, input values, `choose` table, recurrence references, and edit
permission. It changes only the native `along` table to max(x,y), together
with the descriptive model name. The whole output is now

\[
q\!\left(\min_{P:s\leadsto t}\max_{e\in P} c_e\right).
\]

This measures the smallest achievable worst-edge cost along a route. Its
interpretation differs from minimizing the total cost. The identity of edge
records and edge-cost categories is preserved literally; output labels are
aligned as categories of the optimum *under the named scoring law*. A label
under the sum law and the same label under the maximum law do not assert
the same property of the original integer costs. Any later effect-preserving
continuation must say which law defines its desired score.

Here q(max(x,y)) = max(q(x),q(y)) by monotonicity; the same quotient argument
therefore proves exactness. Both finite laws have `choose` identity `2+`,
`along` identity `0`, and absorbing `2+` for `along`. Associativity,
commutativity and the two distributive laws are finite identities checked
by the independent verifier. The finite quotient merges high costs that
the unbounded source distinguishes. It does not add an absent-edge input
category; the graph topology is fixed and all its edges remain present.

## Translation work charged to the native author

The authored translation fixes one sort with three labels, two binary
operation tables with 18 rows, five editable input records, five computation
nodes in the recurrence, one output reference, one intervention permission,
and the native graph interpretation. The presentation rewrite has six
computation nodes. The changed law requires a second nine-row `along`
table; the other nine table rows are identical. JSON serialization repeats
the complete tables in each of the three model files, so there are 54
serialized primitive rows across them, not 18 in the package. Neither
graph interpretation, finite quotient, nor rewrite proof is free discovery
by the compiler. Their derivations are part of this brief.

No source file contains a useful unary-response kind, scope-response
partition, proposed edit group, mark correspondence, view layout, query
instance, target set, or replacement command. Native route structure and
the evaluation DAG are supplied because they define the native problem.

## Independent check boundary

The independent evaluator will enumerate directed paths directly from
`native-network.json`, score complete routes with Python integer sum or
maximum, take their minimum, and cap only that final score. It will not
import the compiler, its unary closure, its context derivations, or its
response tables. A second small interpreter will read only the native
operation tables and DAG to compare all assignments against that path
evaluation. It will verify the presentation equality, exact native table
translation, finite identities, and integrity of the selection hashes.
Its saved audit will report aggregate checks, not select a later query.
