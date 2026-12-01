#import "theme.typ": *

// =========================================================================
// COVER PAGE
// =========================================================================
#page(header: none, footer: none)[
  #v(0.55in)
  #block(width: full-w, {
    text(font: "Inter", size: 9.5pt, weight: "bold", fill: cobalt, tracking: 0.16em, upper("A Guide to Mathematical Structure & Visual Reasoning"))
    v(0.45em)
    text(font: "Inter", size: 32pt, weight: "bold", fill: slate-dark, "Diagrammatic Maximalism")
    v(0.35em)
    text(font: "Libertinus Serif", size: 15.5pt, style: "italic", fill: ink-muted, "From Mathematical Specifications to Geometry, Proofs, and Interactive Views")
    v(0.75em)
    line(length: 2.6in, stroke: 2.6pt + cobalt)
  })

  #v(0.5in)
  #fullwidth(
    image("../figures/fig01_cover_motif.svg", width: 100%)
  )

  #v(0.5in)
  #block(width: 5.8in, {
    set text(size: 10.6pt, fill: ink)
    set par(leading: 0.70em, justify: false)
    [
      Start with an unambiguous specification of a mathematical subject---axioms, finite operation tables, a space with distances, or a list of forbidden patterns. Which diagrammatic representations does the mathematics itself determine, what can a reader infer or manipulate directly from them, and where do sharp algorithmic or geometric limits intervene?
    ]
    v(0.5em)
    [
      This guide brings together the central theorems, constructions, counterexamples, and open problems of diagrammatic maximalism: from polytopes, formal concepts, and visual proofs to wiring calculi, proof surfaces, local editing, continuous dragging, and planar physical networks.
    ]
  })

  #v(1fr)
  #block(width: full-w, {
    line(length: 100%, stroke: 0.6pt + rule-color)
    v(0.45em)
    text(font: "Inter", size: 8.2pt, fill: ink-muted, "Diagrammatic Maximalism  ·  Geometry, Proofs, Computability, and Interface Design")
  })
]

// =========================================================================
// PREFACE: HOW TO USE THIS GUIDE
// =========================================================================
#current-part.update("How to Use This Guide")

#heading(level: 1, numbering: none)[How to Use This Guide]

Mathematics is usually written as linear strings of symbols, with pictures added afterward as illustrations. *Diagrammatic maximalism* turns that habit upside down: it asks how to realize mathematical structure directly by geometric and combinatorial structure, so that construction, reasoning, and proof become directly visible and manipulable.

This guide organizes the mathematical results of the subject into a single self-contained narrative---arranged in the order a mathematician or interface designer naturally encounters the questions when moving from a formal specification to working diagrams.

=== Organization of the Book

- *Part I (Foundations)* begins with one permutation drawn in five synchronized ways, separates genuine geometric composition from disguised syntax, derives visual proofs from algebraic symmetries, and develops an objective framework for diagram quality.
- *Part II (Objects, Models, and Metrics)* shows how symmetry groups, finite tables, homogeneous structures, and metric spaces determine their own polytopes, token orders, formal concepts, intrinsic marks, meshes, and coordinate axes.
- *Part III (Wiring Calculi and Cross-Language Bridges)* covers automatic discovery of the four canonical wiring media (bare wires, bends, sharing, and junctions), maps the undecidability cliff for macros, gluing, and multi-pane views, and develops view menus and cross-language bridge rules.
- *Part IV (Proof Geometry, Editing, and Motion)* brings diagrams to life: higher-dimensional pasting, classical vs. multiplicative proof surfaces, dependent-type graph normalization, bounded repaint locality, coherent undo, continuous dragging through singularities, and stateless role-assignment modes.
- *Part V (Constraint Puzzles, Physics, and the Open Frontier)* covers planar crossovers, sharp pin-conflict explanations, planar mass--spring synthesis versus approximation, the twenty-eight independently replayed foundational and synthesis pillars (`Q55`--`Q82`, all integrated in `tools/dm.py`, spanning forward/inverse law absorption, crossings/Fano burden decomposition, manipulable proof nets, Declarative Dragging `D2` & hybrid wall-crossing combinators, SONC proofs, proof-by-dragging, bidirectional lenses, visual counterexamples, finite-resolution conditioning, parametric zooming, algorithm execution geometry, functorial diagrams, probabilistic/transport/martingale substrates, 2-categorical isotopy & coherence polytopes, spectral/operator geometry, heterogeneous substrate gluing, and simplicial homology/torsion/persistence), the three active Tier-1 open problems led by the flagship Universal Theory of Diagrammatic Realizability (`Q83`--`Q85`), and a practical field guide matching design tasks to theorems.

=== Reading the Signposts

Every chapter opens with a concrete *Opening Puzzle* introducing the tension before any general formalism appears. Throughout the text, four color-coded callouts let you skim or dive deep as needed: *Proof Idea* (the intuitive geometric or algorithmic mechanism), *Key Result* (exact characterizations and computability boundaries), *Sharp Counterexample* (small instances that refute tempting generalizations), and *Designer's Takeaway* (what an interface or proof editor can safely promise). Brief outer-margin notes flag subtle pitfalls right beside the text. If you already have a specific design task in mind, jump straight to the *Designer's Field Guide* in Chapter 10 or the *Thematic Decision Reference* in the Appendix.

#pagebreak()

// =========================================================================
// TABLE OF CONTENTS
// =========================================================================
#current-part.update("Contents")
#heading(level: 1, numbering: none, outlined: false)[Contents]

#block(width: full-w, {
  set text(font: "Inter", size: 9.2pt)
  outline(
    title: none,
    depth: 2,
    indent: 1.4em,
  )
})

#pagebreak()
