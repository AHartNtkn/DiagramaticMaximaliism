# Calculate on summary marks and realize them in the native subject

Given a finite set with complete tables for any number of total operations, derive the smallest proper nonconstant summaries on which all the operations can be performed. For each, find every smallest closed choice of native states that represents every mark. These support two uses. A reader can compute which class contains a result without keeping the entire native value. A reader who also wants to perform concrete operations inside one chosen realization may need to retain several native states per mark. That realization acts on chosen representatives. The class alone can leave the original specimen ambiguous.

From the repository root, run

```sh
python3 tools/dm.py run operation_summaries examples/stations.json /tmp/station-summary.json --html /tmp/station-summary.html
python3 tools/dm.py check operation_summaries examples/stations.json /tmp/station-summary.json
```

Open the HTML. With one operation that advances through six stations, alternating stations share one mark. Read A, C or E as mark 0, then advance to mark 1. Expand the native realization to see how the same step takes A to B and C to D. A reader who promises closure under further advances must keep all six stations. Change both commands to use `examples/exchange.json`, where a second operation interchanges A and D. The alternating summary can no longer perform that operation. The smallest summary now has three marks pairing A with D, B with E and C with F. Each summary panel includes both the table on the marks and all minimum closed native realizations. The JSON also gives failed representative equations and the projections from joint readings to their component views.

The input supplies `elements` and `operations`. Each operation specifies its name, arity and table of result positions. List arguments in lexicographic order, with the last index varying fastest. A constant has arity zero and a one-cell table. Optional `name` labels the drawing. The method enumerates congruences, all transversals of the smallest proper nonconstant quotients, and intersections of *pairs* of such quotients. Its state minimum counts distinguishable values in a register for a selected realization, apart from lookup tables, syntax, display and evaluator storage. Enumeration and output size can grow rapidly. The independent checker covers arbitrary tables through eight elements and algebras with a verified group operation through sixteen.

Preserving all operations in a small summary and performing them on coherent representatives are supplied design aims. An empty set of summaries establishes nothing about the usefulness of other diagrams for the subject. [Mathematical guarantees and independent checks](../../../archive/docs/research/addressed/Q167.md)

## Does an equation on the marks hold on native objects?

From the repository root, run the same reading on two native tables.

```sh
python3 tools/engines/operation_summaries/summary_inferences.py tools/engines/operation_summaries/examples/cyclic_addition.json tools/engines/operation_summaries/examples/twice.json
python3 tools/engines/operation_summaries/summary_inferences.py tools/engines/operation_summaries/examples/bit_addition.json tools/engines/operation_summaries/examples/twice.json
```

The first method derives the minimum summaries. The use file selects the summary containing the class {00, 10}, which identifies it uniquely on these inputs. Its actual operation tables and the original tables pass into [inference across models](../model_inferences/README.md). The use file supplies the displayed terms, the observation contract and a native value for x. The mathematical interpretation here is explicit. Each set of generator tables designates the entire class of algebras satisfying its common identities, including products, subalgebras and homomorphic images. The program checks the inference for three choices of generators and recovers the displayed terms on the selected specimen and its projection.

| Native combination | Twice 01 in the specimen | Twice its mark | Is doubling to zero licensed throughout the generated class? |
| --- | --- | --- | --- |
| Addition modulo four | 10 | {00, 10} | Yes for the summary class. No for the native class or the two generators together. |
| Bitwise addition modulo two | 00 | {00, 10} | Yes in all three model classes. |

The first source permits a reader to infer the neutral *mark*. Substituting the native value 00 would give a false reading at 01. The distinction vanishes for this equation after changing the source operation. The workflow accepts other finite sources with distinct operation names, a class of labels picking out exactly one smallest summary, and a usable native term brief. Native and projected valuations must satisfy the specified observations. [Handoff program](summary_inferences.py) · [Terms and valuation](examples/twice.json)
