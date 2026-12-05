# Derive a notation that another author can use

Give the compiler possible native states, operations and observations, along with the raw marks authors can create, scan or alter. It finds which native objects can share a mark throughout the promised future work. It then derives a public codebook and an action for each legal combination of received pages. A physically sealed mark may distinguish two values perfectly and still fail to support the next edit.

## From native operations to a codebook

From the repository root run

```sh
python3 tools/dm.py run public_notations build examples/dial.json /tmp/dial-notation.json --html /tmp/dial-notation.html
python3 tools/dm.py check public_notations examples/dial.json /tmp/dial-notation.json
python3 tools/dm.py run public_notations apply examples/dial.json /tmp/dial-notation.json advance '●○○'
```

The source gives three states, their readings and a three-cycle. The medium can write each spot and rotate an existing inscription. The compiler finds three equally good conventions. With the displayed convention, advancing the left spot produces the middle spot, which its next reader interprets as *heat*. Change the native advance table from `[1,2,0]` to `[0,2,1]`. All three values still fit but rotating the page cannot implement a transposition. [Input](examples/dial.json) · [Independent check of all 27 transition laws](test_notations.py)

The synthesis input uses explicit, finite deterministic native tables (with null for undefined operation tuples), full scans of finitely many raw pages, initial writers and a separate collection of available physical actions. Optional `required_legal` names page indices that every solution must accept. Any independently created legal page may be given to the next author. In the [alternative spellings example](examples/noncanonical.json), an author may hand over either a preferred spelling or an alternative that the solver had to accommodate. The report includes every tied optimal decoder and a native representative of each accepted class. The checker compares the claimed optimum with exhaustive search and checks each feasible action against the native operation on every applicable native tuple.

The search minimizes the worst single request cost under the stated scan, write, handoff and witness costs. With q future-use classes and m raw pages it tries (q+1)ᵐ decoder assignments. The designer supplies the possibilities and prices of physical action and what counts as a native use. The finite method leaves out the costs of computation and distributing the codebook.

## Receive, compose and revise actual inscriptions

The following commands read monochrome P1 bitmap content and public operation requests. A new process can carry out the next step on the resulting file.

```sh
python3 tools/dm.py run public_notations strip-compose examples/alice.pbm examples/bob.pbm /tmp/combined-strip.pbm
python3 tools/dm.py run public_notations strip-replace /tmp/combined-strip.pbm 4 1 /tmp/revised-strip.pbm
python3 tools/dm.py run public_notations strip-read /tmp/revised-strip.pbm --html /tmp/received-strip.html
python3 tools/dm.py run public_notations network-compose examples/compose_request.json /tmp/joined-network.pbm examples/alice_left.pbm examples/bob_right.pbm
python3 tools/dm.py run public_notations network-read /tmp/joined-network.pbm --html /tmp/received-network.html
```

To start from native data, `strip-write VALUE PAGE` creates a literal strip. `network-write SOURCE PAGE` accepts a native boundary partition and optional pins, and writes a wiring of those publicly ordered ports. [Example partition](examples/wire-ports.json)

For ordered integer subtraction, positional edits and evaluation determine a coefficient sign for each leaf. The first two signs are forced. Arbitrary spaces between occupied columns are allowed. The initial combined value is 4. The changed final operand yields 3 and a native tree exhibiting the reading. Other source trees can have the same sign pattern. Recovering the actual construction chronology would require more marks. With addition, pass `--mode add` for an addition inscription. The first row locates operand columns, the second carries variable coefficients, the third carries the integer sign and further rows carry magnitude. Magnitude rows can grow to accommodate a replacement.

In the network example, the authors join and hide two named boundary endpoints by side and index. Received pixels determine the equality classes, including whether intersecting wires share a junction. Both surviving ports must read 1. An incompatible pair of pins instead yields a path proving their conflict. Compare [a crossing](examples/cross_edited.pbm) and [a junction](examples/join_edited.pbm) with `network-read`. General gluing presupposes the supplied port identifications. The model assumes registered, readable pixels, an observable orientation frame and the stated single-cell marking convention. The two structural compilers exhibit specific unbounded families, with fixed decoding rules derived for their native operations. [Mathematical scope, proofs and review](../../../archive/docs/research/addressed/Q171.md)
