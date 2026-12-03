# Which subjects can a designer actually bring?

## The concentration in the research questions

Five of the six question lines Q134–Q139 start by asking for explicit finite data. The count uses the latest issued brief in each line. The mathematical goals vary considerably.

| Question | What the researcher receives |
| --- | --- |
| [Q134](../docs/research/archive/Q134-request-02.md) | Local Boolean constraint tables and a tree on which to compose them. |
| [Q135](../docs/research/archive/Q135-request-02.md) | A public binary compatibility table and independently prepared inputs. |
| [Q136](../docs/research/archive/Q136-request-01.md) | A finite set of construction rules describing unbounded inventories and histories. |
| [Q137](../docs/research/archive/Q137-request-01.md) | Finite state sets and command tables. |
| [Q138](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/665076561aeec40f77ed2cc33f3268bc8345940c/docs/research/open/Q138-request-01.md) | A function value for every joint assignment. |
| [Q139](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/665076561aeec40f77ed2cc33f3268bc8345940c/docs/research/open/Q139-request-01.md) | Explicit finite sorts and true tuples. |

These inputs let us withhold the intended factorization or drawing and still check an answer exhaustively on a small instance. This served a genuine purpose. The two active briefs would both leave the cost of *obtaining* their inputs outside their guarantees. For example, on thirty Boolean inputs an even-parity test has a billion-entry function table and more than half a billion satisfying tuples. A tiny defining equation already gives the designer the subject. On real-valued models, enumeration also raises the mathematical question of what is preserved between sample points.

The older results include exact charts over a continuum, proofs about recursively nested terms, and finite rules with unbounded executions. The chart method supplies a language of ordered roots. The normalization theorem takes elaborated well-typed terms, and the construction-rule engine addresses particular families. A list of fields served would obscure these distinctions. [Root-coordinate charts](../../tools/engines/root_coordinate_proofs/README.md) · [Normalization for dependent products](../docs/research/addressed/Q06.md) · [Unbounded construction rules](../../tools/engines/construction_proofs/README.md)

## What transferred on independently sourced cases

| Source and ordinary method | What the toolkit produced | Where a person supplied meaning |
| --- | --- | --- |
| WCAG text contrast. Compare the luminance ratio directly with 4.5. | On background luminance 9/50 the polynomial engine found the dark and light boundaries 1/900 and 197/200. At background 1/5 only the dark interval remains. A single checked partition covers every foreground luminance. [Runnable source and calculation](../../tools/engines/root_coordinate_proofs/README.md#check-a-text-contrast-threshold) | The author selected the threshold, expressed the two branches, and started after conversion from encoded colours to luminance. The standard specifies how to perform that conversion. The chart grammar comes from the engine. |
| [Berkeley graduate admissions](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UCBAdmissions.html). The published table contains 24 counts for 4,526 applications. R already illustrates a mosaic display. | Pooled and department-specific tables gave fourteen checked mosaics, counting both orientations. Pooled admission rates were 1198/2691 for men and 557/1835 for women. Women had higher rates in departments A, B, D and F. Men had higher rates in C and E. | The author assigned the three axes and chose the pooling and conditioning. The tabulation supports a descriptive answer. Deciding which reference population to use for a standardized comparison requires an additional judgment. |
| [SciPy maximum flow](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csgraph.maximum_flow.html). The standard six-node example maximizes throughput and gives 23. | The conservation workspace accepted a throughput of 23 and gave a separating cut at 24. Lowering the capacity of arc 4→5 from 4 to 3 reduced the independent optimum to 22 and the workspace refused 23. [Workspace](../../tools/engines/conservation_workspace/README.md) | The author converted the capacity matrix to incidence equations and chose a fixed-throughput feasibility question. Interpreting the normalized arrows requires the correspondence with the original arc variables. |

To reproduce the admissions input, order the axes as reported gender (Male, Female), admission (Admitted, Rejected), and department (A through F). Set each entry of the joint table to the published count divided by 4,526 as an exact rational. Use a single table system and run the [mosaic producer, checker and HTML renderer](../../tools/engines/probabilistic_diagrams/README.md). For the flow check, give each positive matrix entry one arc variable with lower bound zero and upper bound its capacity. Impose net outflow equal to the candidate throughput at node 0, the opposite at node 5, and zero elsewhere.

These checks establish conditional reuse and exact consequences on those inputs. They supply no estimate of the fraction of outside problems covered, speedup over the ordinary method, or benefit to human readers.

## Priority decision

Retain the two issued requests. Recovering compositional structure and representing legitimate symmetry are distinct problems even for a designer who already has complete data. Prioritize one question where enumerating all settings cannot supply an answer. Q140 asks whether a reader can tell which moves are possible under competing limits and recover the actual motion or its obstruction from the defining laws. Two models can have the same attainable readings while disagreeing about which moves are possible. This makes the test discriminate between a diagram that plots the readings and one that explains what the source permits. The two-link mechanism and the piecewise-linear route model play different roles in testing the same principle. The readings and task are given. Discovery of the designer’s priorities and interpretation of empirical data remain separate issues.

Apply the broader test when making a practical claim elsewhere. Record the source as used outside the toolkit, the choices a designer supplied, the question answered back in the original terms, a change that should affect the answer, and the cost compared with the ordinary way to answer it. A further domain catalogue would give little evidence about these steps.
