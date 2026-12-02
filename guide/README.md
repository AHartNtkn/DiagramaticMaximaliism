# Diagrammatic Maximalism

[Read the PDF guide](Diagrammatic_Maximalism_Guide.pdf) for the mathematical constructions, worked examples, and limits of diagram synthesis. Chapter 2 treats visual evidence and incidental structure. Chapter 3 derives feasible mixture diagrams and complementary views of permutations. Chapter 10 shows how chart choice, proof validity and gesture repair interact, and how a reader can distinguish finite examples from a guarantee across all sizes.

Try the [interactive mixing example](../docs/domain-problems/mixing/README.md) to construct a state or give a certificate of unreachability. The [runnable tools](../tools/README.md) generate certified refinement diagrams, discover finite structure (edit cuts, independent factors, congruences, formal concepts, elementary Petri nets, symmetries), derive state measurements, bound Boolean pin conflicts and compare wire models. For the precise statements of the open mathematical problems, see the [research index](../docs/research/README.md).

## Build the guide

Install the Python package `typst` and the Inter font family. Run the following command from the repository root to generate the figures and compile the PDF.

```bash
python3 guide/build.py
```

[Typst sources](src/) · [Figure generator](figures/generate_figures.py)
