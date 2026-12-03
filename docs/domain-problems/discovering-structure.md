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

## From edit cuts to general grammar-relative carrier discovery

Partial-cube edit cuts solve one concrete discovery problem: recovering binary coordinates from an undirected edit graph without being told the coordinates in advance. For an arbitrary finite mathematical specification—single-sorted or multi-sorted tables of elements, operations, relations, cross-sort actions, and equations with **no supplied medium or domain labels**—the same discovery discipline generalizes across four progressive tiers:

1. **Grammar- and policy-relative anti-table barriers (two-point & 31-profile multi-point).** Unrestricted geometric encodings can disguise any finite table via one-hot coordinate routing and $\min/\max$. Genuine geometric law absorption is therefore strictly **grammar- and policy-relative**: bounded-arity native programs, strict compression ($d < n$), no stored indicator bank, full-domain Tier-$\mathsf{A}$ equation absorption, and staged mixed-grammar bounds—since even compression without a stored bank still allows 2-bit DNF mixed circuits to realize the Horn-obstructed algebra $T_{\mathrm{hard}}$. Multi-point profiles extend two-point Boolean products by union rather than containment (a 2-state meet is non-affine, whereas a 3-cycle lies outside Boolean products), and universal affine dimension strictly separates from least faithful dimension already at $n = 3$ ([canonical carrier discovery](../../archive/docs/research/addressed/Q97.md) · [multi-point carrier discovery](../../archive/docs/research/addressed/Q101.md)).
2. **Polynomial-time algebraic discovery beyond small-pool search (up to $|A| = 64$).** Exhaustive coordinate-pool search and full meet-irreducible enumeration ($2^{n-1}-1$ coatoms on an identity algebra) blow up exponentially. Instead, greedy pair-avoiding congruence maximization finds $\le n-1$ separating subdirectly irreducible (SI) quotients in polynomial time and lowers directly into four structured families with strict compression $0 < d < |A|$ ([algebraic carrier discovery](../../archive/docs/research/addressed/Q105.md)):
   - *Matrix-affine quotients:* exact universal quotient $U = V/W$ over $\mathbb{Q}$ and $\mathbb{F}_{2,3,5,7}$ (scalar compression to $d = 1$ over $\mathbb{Q}$ or $\lceil\log_p n\rceil$ over $\mathbb{F}_p$), sharp cyclotomic $p-1$ lower bounds for $p$-cycles, and fixed-matrix-affine obstructions such as $R_8$ (which admits a nonlinear 2D rational reflection witness).
   - *Birkhoff/Dilworth distributive lattices:* minimum coordinate dimension $d_{\min} = \operatorname{width}(J(L))$ computed via join-irreducibles and bipartite matching, closed 5-element $M_3/N_5$ non-distributivity obstructions, and bit-parallel Boolean threshold law absorption.
   - *Compressed permutation & orthogonal group actions:* polynomial structural subgroup orbits ($\le 3$ coset orbits), exact rational reduced permutation modules ($G = I+J = XX^{\mathsf T}$ with entries in $\{-1,0,1\}$), and the sharp prime-power cyclic obstruction $\mu(C_{p^k}) = p^k$.
   - *Synthetic projective coordinatization:* direct planar-ternary-ring coordinatization of prime projective planes $PG(2,p)$ without coordinate-pool enumeration, paired with exact characteristic obstructions ($\det = -2$ for Fano, $\det = 3$ for $PG(2,3)$).
3. **Compositional multi-family coupled discovery.** When a specification mixes multiple sorts, operations, and cross-sort actions, heterogeneous congruence/SI factorization and direct/fiber products ($\theta \circ \eta = \theta \vee \eta$) split the problem across contrasting geometric families—achieving polynomial logarithmic-dimension scaling ($m+3$ on $A_m = \{0,1\}^m \times S_3$ of size $6\cdot 2^m$) where every restricted single-family grammar fails. Two sharp structural boundaries govern decomposition:
   - *Relational lifting & cross-sort descent:* an $r$-ary relation lifts losslessly across quotients $q_i$ **if and only if** $R = \bigcap_i (q_i^r)^{-1}(q_i^r[R])$ (witnessed by minimal 3-chain and 4-state non-factorable coupled-relation obstructions), and cross-sort morphisms descend iff $\ker p \subseteq \ker(q \circ f)$.
   - *Typed cross-family couplings & factor-vs.-joint Pareto conflicts:* linking factors via typed maps (`permute`, `matrix_action`, `affine`, `lattice`, `projective_linear`) reveals that locally optimal factor carriers can clash globally—for instance, a 1D vs. 2D $\mathbb{Q}$ three-cycle coupling conflict (generalizing to prime $p$-cycles via Eisenstein irreducibility, contrasted with an $\mathbb{F}_3$ control) forces a non-scalarized trade-off between factor compactness and native linear coupling ([compositional carrier discovery](../../archive/docs/research/addressed/Q106.md)).
4. **Task-conditioned carrier synthesis & reader-driven medium selection.** Adding an explicit reader task $T$ and modality cost profile determines not only *what* distinctions must survive, via $r$-ary coordinatewise syntactic congruences ($\theta^r \subseteq \ker T$) and greatest congruence refinement ($q_{\theta^*} = p \circ \phi$), but also *which* geometric medium wins:
   - *Coarsest-only search trap:* searching only the coarsest task-sufficient quotient can miss the optimal diagram—a strictly finer congruence can unlock a native geometric medium with strictly lower spatial reading cost.
   - *Single-subject, three-task divergence & modality flips:* on one fixed 4-element cyclic structure, three different tasks yield three disjoint optimal media (square, axial orbit, polynomial) with no common minimizer; on fixed $(\mathbb{F}_2^2, \text{parity})$, shifting only reader modality weights strictly flips the Pareto optimum from `(1,2)` to `(2,1)`.
   - *Linked two-view dominance & complexity:* a coordinated two-view pair can strictly dominate every single-view carrier even after charging view-switch and coupling costs (`3/2 < 2`), while general adaptive primitive-cost minimization and multi-view selection are NP-hard ([task-conditioned carrier synthesis](../../archive/docs/research/addressed/Q108.md)).

## Compare the activities available before selecting a task

For bits subject to affine equations, the same object can be drawn in several lossless coordinate systems. The source may also give linear maps such as a boundary or a sum of coefficients. The device allows a reader to inspect one stored bit or toggle it. For each proposed basis the compiler gives the original meaning of those actions. A parity needs one inspection for each nonzero coefficient in its expression in the displayed bits. Even an adaptive exact reader must inspect them all: flipping an unread contributing bit is compatible with the transcript and reverses the result.

Consider four switches with $a+b+c+d=1$ modulo two and structural readings $a+b$ and $b+c$. One display stores $b,c,d$. Another stores $a+b+1$, $b+c$ and $b$. In the first, $a+b=1+c+d$ costs two inspections, while $c$ costs one. In the second these costs reverse. Toggling only the last displayed bit in the second changes all four original switches and preserves both structural readings. The first needs three toggles for the same change. The designer can now choose which activity matters. This comparison assumes addressable binary cells and supplied linear structure. [Generate the two drawings and try the edit](../../tools/engines/affine_activity_views/README.md)

## When local tables determine a cut

Supply Boolean variables and a tree of tables of allowed tuples. A variable must occur on a connected subtree. For example, let one table require odd parity of $(a,y,z)$ and another permit exactly the triples $y\ge z\ge b$. Their natural join projects onto precisely $a\ge z\ge b$. For each such triple the forgotten bit is recovered as $y=1\mathbin{\oplus}a\mathbin{\oplus}z$. Both discoveries can be checked by listing the four joined rows. The table entries suffice to find these laws even when the variables have arbitrary names.

Repeat the pair along a path with each output $b$ serving as the next input $a$. The retained bits decrease down the path, so every full solution is specified by the position where ones turn to zeros, including the all-zero and all-one cases. Commit the first bit to zero and the last to one. The cut would need to end before the first position and after the last. After checking the source-to-cut interpretation once, the two visible bounds explain the refusal and remain useful for another choice. Altering one table in the path can admit a completion, so validating the interpretation against a fresh source still requires inspecting the whole path. An exact algorithm that balances the products of transfer matrices can match the cut index’s logarithmic update cost. The cut gives the reader a meaning for the shared state. Other valid input trees have an exact fallback. A separate recognition procedure counts completions and tests the candidate endpoint rows. It recovers this specific cut-and-flag language whenever it exists on the named variables, even if a redundant factor hides the local derivation. [Build and inspect a mixed constraint diagram](../../tools/engines/mixed_constraint_views/README.md)

## Runnable discovery workflows

All five levels run directly with exact arithmetic and standalone verification via [`tools/dm.py`](../../tools/dm.py) and [`tools/structure_discovery.py`](../../tools/structure_discovery.py):

```sh
python3 tools/structure_discovery.py edit-cuts tools/examples/square_edits.json
python3 tools/dm.py audit tools/engines/algebraic_carrier_discovery/probes/s4.spec.json
python3 tools/dm.py audit tools/engines/compositional_carriers/probes/symmetry_on_boolean.json
python3 tools/dm.py audit tools/engines/task_carrier_synthesis/probes/02-three-media.json
python3 tools/dm.py build tools/engines/algebraic_carrier_discovery/probes/fano.spec.json -o /tmp/dm-fano-workbench.html
python3 tools/dm.py pipeline tools/substrate_synthesizer/inputs/transfer_05.json --engine compositional
```

[Conceptual framework](../framework.md) · [Mathematical methods](../methods.md) · [Instance views](instance-views.md) · [Judging diagram quality](diagram-quality.md)
