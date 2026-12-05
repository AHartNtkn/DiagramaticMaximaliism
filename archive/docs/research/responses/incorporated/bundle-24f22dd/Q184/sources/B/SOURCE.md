# Weighted network equilibrium

## Native sets and data

The vertex set is `V = {0,…,11}`. An edge is an unordered pair of distinct
vertices with a positive rational conductance. `edges.csv` specifies every
edge. The columns are `edge_id,u,v,conductance`, with `u < v`. The edge
identifiers are the integers from 0 through 17. For current measurements,
the orientation of an edge is from its listed endpoint `u` to its listed
endpoint `v`.

The boundary vertices, in boundary-coordinate order, are

`B = (0, 1, 2, 9, 10, 11)`.

The remaining vertices are

`J = (3, 4, 5, 6, 7, 8)`.

A boundary assignment is a tuple `s = (s₀,…,s₅) ∈ Q⁶`. Its coordinate
`sᵢ` prescribes the temperature at vertex `Bᵢ`.

## Native law

For a boundary assignment `s`, the temperature values `t_v ∈ Q`, one for
each `v ∈ V`, are specified by

```
t_(B_i) = s_i                                      for i = 0,…,5,

sum_{w : {v,w} is an edge} c_{v,w} (t_v - t_w) = 0  for v ∈ J.
```

Here `c_{v,w}` is the conductance of the edge `{v,w}`. The evaluator solves
these equations over the rational numbers.

For an edge with listed endpoints `(u,v)` and conductance `c`, its oriented
current is

`j_(u,v) = c (t_u - t_v)`.

The external injection at a boundary vertex `b` is

`q_b = sum_{w : {b,w} is an edge} c_{b,w} (t_b - t_w)`.

A positive `j_(u,v)` denotes current from `u` to `v`. A positive `q_b`
denotes injection into the network at `b`.

## Finite experiment set

The experiment identifiers are `E = {0,…,63}`. For experiment `e`, the
boundary assignment is

`s_i(e) = floor(e / 2^i) mod 2`, for `i = 0,…,5`.

`experiments.csv` gives every experiment and its boundary assignment. Its
columns are `experiment_id,s_0,s_1,s_2,s_9,s_10,s_11`; the suffix of each
`s` column is the boundary vertex, rather than a tuple coordinate.

`measurements.csv` gives all prescribed native measurements for every
experiment. Its columns are the experiment identifier, temperatures
`t_0` through `t_11`, currents `j_0` through `j_17` in edge-identifier
order, and injections `q_0,q_1,q_2,q_9,q_10,q_11`. Each numerical entry
is an integer or a reduced fraction with positive denominator.

## Evaluation

`evaluator.py` uses exact rational arithmetic and has no external
dependencies. It reads the adjacent `edges.csv` file. Its command forms
are:

```
python evaluator.py experiment experiment_id
python evaluator.py boundary s_0 s_1 s_2 s_9 s_10 s_11
```

The first form evaluates one experiment from `E`. The second form accepts
six rational strings in boundary-coordinate order and evaluates the same
native law for those boundary values. Each command prints JSON with
`boundary`, `temperature`, `current`, and `injection` arrays. Array order
is boundary-coordinate order, vertex-identifier order, edge-identifier
order, and boundary-coordinate order, respectively. All numerical array
entries are exact rational strings. The experiment form also prints its
`experiment_id`.
