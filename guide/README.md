# Diagrammatic Maximalism: A Guided Synthesis

This folder contains the compiled textbook-style PDF guide synthesizing all technical discoveries across the repository—all fifty-one numbered research lines (`Q01`–`Q51`), all fifteen standalone technical analyses in `docs/research/addressed/`, the eleven domain-design briefs in `docs/domain-problems/`, the nine deferred proposals, and the five open frontier questions.

- **Compiled PDF:** [`Diagrammatic_Maximalism_Guide.pdf`](Diagrammatic_Maximalism_Guide.pdf)
- **Modular Typst sources:** [`src/`](src/)
- **Custom vector diagrams:** [`figures/`](figures/) (14 mathematically generated SVG figures)

## Style Lineage

The exposition and layout deliberately model five classic technical textbooks celebrated for readability and visual clarity:

1. **Tristan Needham** (*Visual Complex Analysis*; *Visual Differential Geometry and Forms*) — concrete visual configurations before general formalisms; geometric explanations of *why* obstructions must occur.
2. **Michael Sipser** (*Introduction to the Theory of Computation*) — intuitive *Proof Idea* boxes ahead of sharp theorems and scannable decidability-frontier tables.
3. **Ronald L. Graham, Donald E. Knuth, & Oren Patashnik** (*Concrete Mathematics*) — small-case warmups, honest exploration of tempting false leads shattered by sharp counterexamples, and outer-margin signposts.
4. **Edward R. Tufte** (*The Visual Display of Quantitative Information*; *Envisioning Information*) — asymmetric page geometry with a dedicated outer margin for sidenotes, full-width figures and tables, and restrained four-ink vector graphics.
5. **Brendan Fong & David I. Spivak** (*Seven Sketches in Compositionality*) paired with **Sheldon Axler** (*Linear Algebra Done Right*) — chapter-opening concrete puzzles and color-coded callout blocks (*Proof Idea*, *Key Result*, *Sharp Counterexample*, *Designer's Takeaway*).

## Rebuilding the PDF

Requires Python 3 and the `typst` Python package (`pip install typst`) plus system fonts (`Inter`, `Libertinus Serif` bundled with Typst):

```bash
python3 guide/build.py
```
