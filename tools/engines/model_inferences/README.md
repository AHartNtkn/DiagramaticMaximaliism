# Which marks support an inference throughout a class of models?

Give finite algebras by their operation tables. The class they define consists of **all** algebras satisfying their common identities. Give the named inputs, prior comparisons, terms the task needs to see, and Boolean probes the reader can actually perform. The method derives which displayed terms can be equated, distinguished, or ordered throughout this class, which inferences need a guard, and which pairs of possible assignments the permitted probes cannot separate. It includes infinite models of the stated identities.

Run from the repository root.

```sh
python3 tools/dm.py run model_inferences build examples/rotation.json /tmp/rotation.json --html /tmp/rotation.html
python3 tools/dm.py check model_inferences examples/rotation.json /tmp/rotation.json
python3 tools/dm.py run model_inferences read examples/rotation.json /tmp/rotation.json examples/position.json
```

The source uses one operation, a four-position step. Its identities allow cycles of lengths one, two and four. In the figure, choose **x = twice**. The possible assignments disagree. Select **true** for the two-step return probe. Both surviving assignments license the reading. For **x = once** those two assignments still disagree. Read the separate specimen to see the actual marked values *south*, *west*, *north* and *east*. Replacing the four-position generator with a two-position one makes the two-step return hold before any inspection.

## Inputs and guarantees

The `generators` are nonempty finite algebras of one signature. Each operation has its arity and a complete table in lexicographic input order, last coordinate varying fastest. The `variables` name a selected tuple. Observations `eq` and `neq` list pairs of terms. The `display` associates labels with native terms. A variable or constant is a string, and an application has the form `["op",arg1,arg2]`. The `candidate_relations` list chooses equality, disequality, or order comparisons. An operation named `meet` licenses order when its tables satisfy semilattice laws. The `probes` list gives an identifier, relation, and left and right terms. Explicitly use an empty list when independent inspections are unavailable. Omitting the field makes all equalities between displayed terms available to the reader. [Small complete source](examples/rotation.json) · [Bounded lattice input](examples/diamond_variety.json)

The method constructs the free algebra of term functions on the named inputs, quotients by the prior equations, and finds all congruences preserving the required distinctions. Every legal assignment in every intended model generates an algebra isomorphic to one of these quotients. The assignment can therefore be represented by its whole quotient while the reader combines several observations. The checker separately checks closure, the quotient inventory, the positive and negative examples, guard clauses and minimum worst-case number of unit-cost probes. Use the JSON report to inspect witnesses, full guards and decision trees. The figure lets the reader filter by permitted observations and inspect the equalities within a surviving assignment.

A designer supplies the class interpretation, task terms, comparison vocabulary and available probes. The construction selects the resulting warranted marks and guards. A specimen with extra, unnamed elements can satisfy all named-term observations even when the generated part fails to capture an ambient property such as atomhood. The native readback reports whether the named inputs and constants generate the entire specimen. Resource use can grow rapidly with generator size and variable count. [Mathematical proof and independent controls](../../../archive/docs/research/addressed/Q166.md)
