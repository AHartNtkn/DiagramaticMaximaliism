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
      Given a mathematical subject, what should a learner be able to see, prove or do? Which visible relationship justifies an inference? What disappears when several histories, constructions or proofs have the same result?
    ]
    v(0.5em)
    [
      This guide develops ways to derive candidate diagrams from the mathematics and compare the choices left to the designer. Worked examples pair a successful construction with the conditions under which its reading holds.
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

Chapter 1 starts with two histories, AB and BA. Draw an A as a step right and a B as a step up. The two paths reach the same point. Their common endpoint is sufficient for comparing counts. Undoing the learner’s last step gives a different result on each path. One subject can therefore call for several views of different objects, connected by maps that forget information.

Use the mathematical specification and the intended task to enter the guide. A model can supply the specification as readily as a system of axioms. A diagram may display an individual instance, carry a proof, or let a learner manipulate an expression. The relevant comparison is what the learner can recover from each candidate, what evidence supports the reading, and which choices remain available after an edit.

=== Choose a reading route

- *Show an object and something that determines it.* Chapter 1 separates histories from endpoints. Chapters 3 and 4 construct carriers from structural data. Chapter 6 determines which readings can be translated across views.
- *Make a mathematical inference visible.* Chapter 2 derives geometric arguments and tests whether visual cues carry the claimed information. Chapter 7 treats derivations as objects when their identity, composition or normalization matters.
- *Find a geometry in which an operation is native.* Chapters 3 and 4 infer coordinates, order and factors under stated hypotheses. Chapter 5 tests when graph gluing implements composition in specified wiring languages.
- *Let the learner act or complete a partial construction.* Chapter 8 treats undo, repainting and continuous drags. Chapter 9 works out what partial pin assignments and boundary measurements determine in particular families.
- *Choose between complete designs.* Chapter 10 shows how a proof, a gesture or a finite viewport can rule out an otherwise promising carrier. Its field guide and the Appendix index the technical results by the task they address.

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
