# Recover edit coordinates from a state graph

Suppose a subject gives a finite set of states and the pairs joined by one reversible, unit-cost edit. A learner wants to compare two states and account for **every step of a shortest route**. Can the display give each state the same panel of yes/no readings, so that the number of differing readings is exactly the number of edits needed? The input contains no proposed readings, positions or layout.

A node-link drawing already lets a learner find a route by tracing edges. A successful panel also lets the learner compare two states directly. Each differing reading must change once on every shortest route. The panel describes which distinctions must change. Finding which change can be made next still uses the legal edits.

## Construct the readings

Use the connected, simple, undirected graph of edits. For a disconnected graph, treat each connected component as a separate panel and report unreachable pairs across components. Compute all shortest-path distances within a component by breadth-first search from each state.

1. For each edge joining states u and v, divide the states into those closer to u and those closer to v. A state equally distant from both certifies failure.
2. Keep one copy of each distinct division. Exchanging its two sides gives the same division. Give it one column and put a 0 on one side and a 1 on the other.
3. For every pair of states, count the columns in which their rows differ. Compare the count with their graph distance. If they all agree, return the panel. Otherwise return a mismatching pair together with the edges that supplied its differing columns. A single state needs zero columns.

**Why the test is complete.** In any exact panel the endpoints of an edge differ in a single column. Comparing a third row with these endpoints, all the other columns contribute equally to both distances. The closer endpoint therefore reveals the third state's value in the changing column. This forces exactly the division computed at that edge. Conversely, every nonconstant column must change on some edge, because the graph is connected. Two nonconstant columns cannot give the same division, since an edge crossing it would change both. Thus the construction recovers all the nonconstant readings of *any* solution. A failed test rules out the promised panel, and a passing test gives a minimum-size one. Graphs with such distance-preserving embeddings into binary cubes are called *partial cubes*. [Djoković, *Distance-preserving subgraphs of hypercubes*](https://doi.org/10.1016/0095-8956(73)90010-5)

## Change the allowed edits

Take four states with edits A–B, B–C, C–D. Then allow one more edit, D–A. The divisions and their number change.

| State | Path A–B–C–D | Square A–B–C–D–A |
| --- | --- | --- |
| A | 000 | 00 |
| B | 100 | 10 |
| C | 110 | 11 |
| D | 111 | 01 |

In the path, removing each edge separates the path into the two sides of its reading. From A to C the first two readings must change in that order. In the square, A–B and D–C give the same division, and A–D and B–C give the other. From A to C the two readings can change in either order. Now add the diagonal A–C. State C is one edit from both ends of A–B, so the division for that edge fails. The graph still depicts every legal edit.

Passing the edge-tie test alone is insufficient. In the complete bipartite graph with two left states and three right states, every edge gives a division with no ties. For a particular edge, its endpoints are separated by its own division and by the divisions of the two edges disjoint from it. Their rows would differ in three columns for a single edit. The final distance check detects the obstruction.

## Use the diagram

The divisions belong to the edit graph and are carried along by every graph isomorphism. Column order, choice of 0 or 1 on each side, wording, and screen placement remain design choices. A square permits all four bit patterns, while the three columns of the path permit only four of eight. To implement “flip this reading” at a state, look up the row with just that bit changed and enable the gesture exactly when the row exists. Distance preservation then proves that the gesture is a legal one-step edit. If the domain distinguishes multiple named commands with the same endpoints, retain their identities separately.
