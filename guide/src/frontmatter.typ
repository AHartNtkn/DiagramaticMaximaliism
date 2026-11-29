#import "theme.typ": *

// =========================================================================
// COVER PAGE
// =========================================================================
#page(header: none, footer: none)[
  #v(0.45in)
  #block(width: full-w, {
    text(font: "Inter", size: 9.5pt, weight: "bold", fill: cobalt, tracking: 0.16em, upper("A Guided Synthesis of the Research Programme"))
    v(0.45em)
    text(font: "Inter", size: 32pt, weight: "bold", fill: slate-dark, "Diagrammatic Maximalism")
    v(0.35em)
    text(font: "Libertinus Serif", size: 15.5pt, style: "italic", fill: ink-muted, "From Mathematical Specifications to Geometry, Proofs, and Interactive Views")
    v(0.75em)
    line(length: 2.6in, stroke: 2.6pt + cobalt)
  })

  #v(0.45in)
  #fullwidth(
    image("../figures/fig01_cover_motif.svg", width: 100%)
  )

  #v(0.45in)
  #block(width: 5.8in, {
    set text(size: 10.5pt, fill: ink)
    set par(leading: 0.68em, justify: false)
    [
      Can you hand a computer an unambiguous specification of a piece of mathematics---axioms, finite operation tables, a space with distances, or a list of forbidden patterns---and have it _derive_, _construct_, or _objectively judge_ the diagrams that make that mathematics directly manipulable?
    ]
    v(0.45em)
    [
      This guide weaves together all fifty-one research investigations, fifteen standalone technical analyses, and eleven domain-design briefs of the _Diagrammatic Maximalism_ repository into a single intuitive story: what geometry can automatically express, where sharp algorithmic walls stand, and what remains open at the frontier.
    ]
  })

  #v(1fr)
  #block(width: full-w, {
    line(length: 100%, stroke: 0.6pt + rule-color)
    v(0.45em)
    grid(
      columns: (1fr, auto),
      align: (left, right),
      text(font: "Inter", size: 8.2pt, fill: ink-muted, "Repository: AHartNtkn/DiagramaticMaximaliism  ·  Compiled from addressed, open, and domain-problem records"),
      text(font: "Inter", size: 8.2pt, weight: "semibold", fill: slate-dark, "Edition 1.0"),
    )
  })
]

// =========================================================================
// PREFACE: HOW TO READ THIS GUIDE & STYLE LINEAGE
// =========================================================================
#current-part.update("Preface · How to Read This Guide")

#heading(level: 1, numbering: none)[Preface: How to Read This Guide]

This repository grew rapidly across fifty-one numbered research lines (`Q01` through `Q51`), fifteen standalone technical notes, and a catalogue of concrete domain-design problems. Taken individually, each document answers a razor-sharp mathematical question. Taken together, they reveal a surprisingly cohesive map of what diagrams can and cannot do---spanning polytopes, formal concepts, wiring calculi, proof surfaces, local repainting, continuous dragging, planar spring networks, and automated diagram quality.

The purpose of this guide is to turn that archive into a single _readable_ book. Rather than listing questions in chronological or numerical order, we organize every discovery around the questions a mathematician or interface designer naturally asks when moving from a subject specification to working geometry. Every result carries a small badge such as #qid("Q17") or #qid("Q46") so you can jump straight back to the underlying proof and verification scripts in the repository.

#sidenote(title: "Why style matters")[
  Technical work that spans logic, topology, combinatorics, and UI design easily becomes opaque if written in "definition--theorem--proof" shorthand. Copying proven pedagogical masters keeps the rigor intact while making the intuition unmistakable.
]

=== Our Textbook Style Sources

Before writing a single chapter, we studied five technical textbooks widely celebrated for making subtle, demanding mathematics feel effortless and memorable. Each lent a specific craft technique to the pages that follow:

- *Tristan Needham, _Visual Complex Analysis_ (1997) & _Visual Differential Geometry and Forms_ (2021).* Needham's signature rule is _picture before formula_: introduce a geometric configuration first so the reader sees why a theorem or obstruction is forced before encountering its general proof. Whenever an impossibility theorem appears here---a half-turn swapping two unnamed points, a missing 4-cycle in a star's swap graph, or a crossing diagonal in a spring disk---we show the geometric twist first.
- *Michael Sipser, _Introduction to the Theory of Computation_ (1996/2012).* Much of this programme maps sharp boundaries between decidable synthesis and undecidable walls. Like Sipser, we place a concise *Proof Idea* before subtle theorems and pair every positive algorithm with its nearest impossibility wall in scannable decision-frontier tables.
- *Ronald L. Graham, Donald E. Knuth, & Oren Patashnik, _Concrete Mathematics_ (1989/1994).* Great mathematical prose starts with small concrete cases ($n = 3$ permutations, three parity bits, a four-state switch group), explores tempting false leads honestly until a counterexample shatters them, and uses witty, helpful outer-margin signposts to flag subtleties without derailing the main argument.
- *Edward R. Tufte, _The Visual Display of Quantitative Information_ (1983) & _Envisioning Information_ (1990).* Our asymmetric page pairs a comfortable 70-character prose column with a dedicated outer margin track for brief sidenotes, while wide comparative figures and master tables expand gracefully across the full editorial width. Every custom vector diagram uses a restrained four-ink palette (slate, cobalt, sienna, sage) with direct labels and zero decorative clutter.
- *Brendan Fong & David I. Spivak, _Seven Sketches in Compositionality_ (2019), paired with Sheldon Axler, _Linear Algebra Done Right_.* Every chapter opens with a concrete *Opening Puzzle* framing a real design dilemma before any general theory begins. Throughout the text, four color-coded callout blocks---*Proof Idea*, *Key Result*, *Sharp Counterexample*, and *Designer's Takeaway*---let you skim for theorems, dive into mechanisms, or extract interface design rules at a glance.

=== How the Guide Is Organized

The book unfolds in five parts. *Part I* establishes the founding vision, distinguishes native geometric composition from disguised syntax, and develops visual proof discovery and objective diagram quality. *Part II* explores how mathematical objects, finite models, and metric spaces determine their own polytopes, concept lattices, intrinsic marks, and coordinate axes. *Part III* turns to compositional wiring calculi, view menus, and cross-language bridges. *Part IV* brings diagrams to life as proof geometries, editable synchronized views, and draggable continuous mechanisms. *Part V* examines planar constraint puzzles, physical spring networks, and the five open questions at the current research frontier, followed by a complete reference appendix indexing every question and essay in the repository.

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
