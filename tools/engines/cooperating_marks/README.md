# Coordinate an operation across graphical marks

Each named mark is a bit of the native object. Give the operation by its binary affine matrix, by equations determining the new object, or by specifying a subspace projection. Supply the physical contacts along which the reader may carry information. The compiler finds the independent groups, chooses or accepts a routing tree, and derives the local formulas and order of messages that implement the operation. With a concrete operand it gives a figure and a native readback.

From the repository root run

```sh
python3 tools/dm.py run cooperating_marks examples/even.json /tmp/cooperation.json --html /tmp/cooperation.html
python3 tools/dm.py check cooperating_marks examples/even.json /tmp/cooperation.json
```

Open the figure. The equations preserve the first seven bits and set the last to make the total parity even. On input `10110101` the result is `10110100`. Seven bits of intermediate information travel along the path. Although every preceding native bit matters to the last mark, each edge need carry only the parity accumulated so far. Each message in the figure gives its sender, recipient, local formula and value. Change `input` and rebuild to obtain another native trace.

**Supply a source.** Binary strings list coordinates in site order beginning with site zero. Choose exactly one of the following.

| Native operation | Source fields |
| --- | --- |
| Solve Ay = Bx + c over the two-element field | Invertible square `A` in row strings, optional `B` (identity by default), optional vector `c` |
| Project onto U along V | `U`, `V` as basis-vector strings, together forming a basis. [Projection example](examples/projection.json) |
| Apply the explicit law Mx + b | Square row strings `M`, optional constant `b` |

Give allowed `contacts` as pairs of distinct sites. Omitting them allows all pairs. Positive integer `edge_costs` triples price transmission on selected contacts. Supply `tree` to choose the physical tree or forest explicitly. On a disconnected contact graph an inaccessible input can make the native output impossible under the existing encoding. The result identifies the failed dependency. Duplicate storage and persistent auxiliary caches require separate access assumptions.

**Meaning of the guarantees.** A sender represents exactly which remote linear effects its local inputs can produce. Each directed edge reaches the minimum fixed bit capacity for the chosen tree. The lower bound allows interactive protocols and charges every data-dependent signal across the edge. Topology optimization has additional conditions. On larger unrestricted instances a deterministic spanning tree can be returned without a global optimum. The recoding tests assume a bijection onto independent binary marks, with native XOR or both XOR and AND still executable coordinatewise. Loading a discovered encoding, locating marks and following geometric routes have their own costs. The public checker regenerates the native plan; an independent test compares every edge rank with native residual functions for all 512 three-mark linear laws. [Proofs, costs and checks](../../../archive/docs/research/addressed/Q162.md)
