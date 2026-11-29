// Textbook theme for "Diagrammatic Maximalism: A Guided Synthesis"
// Inspired by Needham, Sipser, Graham-Knuth-Patashnik, Tufte, Fong-Spivak, and Axler.

// Harmonious 4-ink editorial palette (echoing docs/domain-problems/permutation-views.png)
#let ink = rgb("#1B2430")
#let ink-muted = rgb("#526071")
#let slate-dark = rgb("#172536")
#let cobalt = rgb("#1B5698")
#let cobalt-soft = rgb("#EEF4FA")
#let sienna = rgb("#A84824")
#let sienna-soft = rgb("#FDF4F0")
#let sage = rgb("#3A6658")
#let sage-soft = rgb("#F1F7F4")
#let cream = rgb("#FAF8F3")
#let stone = rgb("#F5F4F0")
#let rule-color = rgb("#D3DBE3")

// Page geometry constants (US Letter: 8.5in x 11in)
#let text-w = 5.25in
#let margin-gap = 0.30in
#let margin-w = 1.65in
#let full-w = text-w + margin-gap + margin-w // 7.20in

// Global state to suppress running headers on title / part pages
#let suppress-header = state("suppress-header", false)
#let current-part = state("current-part", "")

// Small badge linking to a repository Question ID (e.g., Q17, Q50)
#let qid(id) = {
  box(
    fill: cobalt-soft,
    stroke: 0.45pt + cobalt.lighten(55%),
    radius: 2.5pt,
    inset: (x: 3.5pt, y: 1.5pt),
    baseline: 12%,
    text(font: "Inter", size: 7.3pt, weight: "semibold", fill: cobalt, id),
  )
}

// Status pills for decision-frontier tables
#let pill-yes(label: "Decidable") = box(
  fill: sage-soft,
  stroke: 0.45pt + sage.lighten(45%),
  radius: 2.5pt,
  inset: (x: 4pt, y: 1.8pt),
  text(font: "Inter", size: 7.2pt, weight: "semibold", fill: sage, label),
)

#let pill-semi(label: "Semi-decidable") = box(
  fill: cobalt-soft,
  stroke: 0.45pt + cobalt.lighten(45%),
  radius: 2.5pt,
  inset: (x: 4pt, y: 1.8pt),
  text(font: "Inter", size: 7.2pt, weight: "semibold", fill: cobalt, label),
)

#let pill-no(label: "Undecidable") = box(
  fill: sienna-soft,
  stroke: 0.45pt + sienna.lighten(45%),
  radius: 2.5pt,
  inset: (x: 4pt, y: 1.8pt),
  text(font: "Inter", size: 7.2pt, weight: "semibold", fill: sienna, label),
)

#let pill-open(label: "Open Frontier") = box(
  fill: rgb("#FEF8E8"),
  stroke: 0.45pt + rgb("#B07A18").lighten(35%),
  radius: 2.5pt,
  inset: (x: 4pt, y: 1.8pt),
  text(font: "Inter", size: 7.2pt, weight: "semibold", fill: rgb("#8C5D0A"), label),
)

// Full-width container spanning main text column + outer margin track
#let fullwidth(body) = {
  block(width: full-w, breakable: false, body)
}

#let fullwidth-breakable(body) = {
  block(width: full-w, breakable: true, body)
}

// Tufte / Concrete Mathematics outer-margin sidenote
// Anchored vertically at the exact call site (never jumps to top of page).
#let sidenote(dy: 0pt, title: none, body) = {
  block(
    width: 0pt,
    height: 0pt,
    above: 0.78em,
    below: 0.78em,
    place(
      left + top,
      dx: text-w + margin-gap,
      dy: dy,
      block(
        width: margin-w,
        inset: (left: 6pt, top: 1pt, bottom: 2pt),
        stroke: (left: 1.2pt + rule-color),
        {
          set par(justify: false, leading: 0.52em, spacing: 0.45em)
          set text(font: "Inter", size: 7.7pt, fill: ink-muted)
          if title != none {
            text(weight: "semibold", fill: slate-dark, title)
            linebreak()
          }
          body
        },
      ),
    ),
  )
}

// Styled textbook callout box helper
#let callout(
  kind,
  title: none,
  ids: (),
  accent: cobalt,
  bg: cobalt-soft,
  full: false,
  body,
) = {
  v(0.45em)
  block(
    width: if full { full-w } else { 100% },
    fill: bg,
    stroke: (left: 2.6pt + accent, top: 0.35pt + accent.lighten(75%), right: 0.35pt + accent.lighten(75%), bottom: 0.35pt + accent.lighten(75%)),
    radius: (right: 3pt),
    inset: (left: 11pt, right: 11pt, top: 8.5pt, bottom: 8.5pt),
    breakable: true,
    {
      grid(
        columns: (1fr, auto),
        column-gutter: 10pt,
        align: (left + top, right + top),
        {
          set par(justify: false, leading: 0.5em)
          text(font: "Inter", size: 8.1pt, weight: "bold", fill: accent, tracking: 0.04em, upper(kind))
          if title != none {
            text(font: "Inter", size: 9.1pt, weight: "semibold", fill: slate-dark, "  ·  " + title)
          }
        },
        if ids.len() > 0 {
          ids.map(id => qid(id)).join(h(3pt))
        },
      )
      v(0.35em)
      set par(leading: 0.62em, spacing: 0.55em)
      body
    },
  )
  v(0.45em)
}

// Specific pedagogical boxes (Sipser / Needham / Axler / Fong-Spivak)
#let idea-box(title: none, ids: (), body) = callout(
  "Proof Idea",
  title: title,
  ids: ids,
  accent: cobalt,
  bg: cobalt-soft,
  body,
)

#let theorem-box(title: none, ids: (), kind: "Key Result", body) = callout(
  kind,
  title: title,
  ids: ids,
  accent: slate-dark,
  bg: cream,
  body,
)

#let counterexample-box(title: none, ids: (), body) = callout(
  "Sharp Counterexample",
  title: title,
  ids: ids,
  accent: sienna,
  bg: sienna-soft,
  body,
)

#let takeaway-box(title: none, ids: (), body) = callout(
  "Designer's Takeaway",
  title: title,
  ids: ids,
  accent: sage,
  bg: sage-soft,
  body,
)

// Chapter opening puzzle (Seven Sketches style)
#let opening-puzzle(title: "Opening Puzzle", body) = {
  v(0.3em)
  block(
    width: 100%,
    fill: stone,
    stroke: (top: 1.2pt + cobalt, bottom: 0.6pt + rule-color),
    inset: (x: 12pt, y: 10pt),
    breakable: true,
    {
      text(font: "Inter", size: 8.0pt, weight: "bold", fill: cobalt, tracking: 0.06em, upper(title))
      v(0.3em)
      set text(size: 10pt, fill: ink)
      set par(leading: 0.65em)
      body
    },
  )
  v(0.6em)
}

// Clean vector figure wrapper (supports standard or full-width)
#let guide-figure(path, caption, width: 100%, full: false, label-name: none) = {
  v(0.55em)
  let raw-fig = figure(
    image(path, width: width),
    caption: {
      set align(left)
      set par(justify: false, leading: 0.54em)
      set text(font: "Inter", size: 8.3pt, fill: ink-muted)
      caption
    },
  )
  let labeled-fig = if label-name != none {
    [#raw-fig #label(label-name)]
  } else {
    raw-fig
  }
  if full {
    block(width: full-w, breakable: false, labeled-fig)
  } else {
    block(width: 100%, breakable: false, labeled-fig)
  }
  v(0.55em)
}

// Editorial Part divider page (completely clean, no running header or footer)
#let part-page(number, title, subtitle, chapters) = {
  current-part.update("Part " + number + " · " + title)
  page(header: none, footer: none)[
    #v(1.35in)
    #block(width: full-w, {
      text(font: "Inter", size: 10pt, weight: "bold", fill: cobalt, tracking: 0.14em, upper("Part " + number))
      v(0.35em)
      text(font: "Inter", size: 25pt, weight: "bold", fill: slate-dark, title)
      v(0.45em)
      line(length: 2.2in, stroke: 2.2pt + cobalt)
      v(0.9em)
      block(width: 5.5in, {
        set text(font: "Libertinus Serif", size: 12pt, style: "italic", fill: ink-muted)
        set par(leading: 0.72em, justify: false)
        subtitle
      })
      v(1.8em)
      block(
        width: 5.8in,
        inset: (left: 12pt, top: 6pt, bottom: 6pt),
        stroke: (left: 1.5pt + rule-color),
        {
          text(font: "Inter", size: 8pt, weight: "bold", fill: ink-muted, tracking: 0.08em, upper("Chapters in this part"))
          v(0.4em)
          for ch in chapters {
            block(below: 0.45em, {
              text(font: "Inter", size: 9.2pt, weight: "semibold", fill: slate-dark, ch.at(0))
              text(font: "Libertinus Serif", size: 9.5pt, fill: ink-muted, " — " + ch.at(1))
            })
          }
        },
      )
    })
  ]
}

// Clean academic table styling
#let guide-table(columns: auto, full: false, headers: (), rows: ()) = {
  v(0.45em)
  let tbl = {
    set text(font: "Inter", size: 8.1pt, fill: ink)
    set par(justify: false, leading: 0.48em)
    table(
      columns: columns,
      inset: (x: 6pt, y: 5pt),
      align: left + top,
      stroke: (x, y) => (
        top: if y == 0 { 1.1pt + slate-dark } else if y == 1 { 0.7pt + slate-dark } else { 0.35pt + rule-color },
        bottom: if y == rows.len() { 1.1pt + slate-dark } else { none },
      ),
      fill: (x, y) => if y == 0 { stone } else if calc.rem(y, 2) == 0 { rgb("#FAFBFC") } else { white },
      table.header(..headers.map(h => text(weight: "bold", fill: slate-dark, h))),
      ..rows.flatten(),
    )
  }
  if full {
    fullwidth-breakable(tbl)
  } else {
    tbl
  }
  v(0.45em)
}

// Main book template wrapper
#let book(title: "", subtitle: "", body) = {
  set document(title: title, author: "Diagrammatic Maximalism Research Programme")

  set page(
    paper: "us-letter",
    margin: (
      top: 0.92in,
      bottom: 0.85in,
      left: 0.65in,
      right: 2.60in, // 8.5 - 0.65 - 2.60 = 5.25in main column; 5.25 + 0.30 + 1.65 = 7.20in full width; right outer edge = 0.65in!
    ),
    header: context {
      let cur-page = here().page()
      let starts-chapter = query(selector(heading.where(level: 1))).any(h => h.location().page() == cur-page)
      if not starts-chapter and not suppress-header.get() {
        let headings = query(selector(heading.where(level: 1)).before(here()))
        let ch-title = if headings.len() > 0 { headings.last().body } else { [] }
        let pnum = counter(page).display()
        block(width: full-w, {
          grid(
            columns: (1fr, auto),
            align: (left + bottom, right + bottom),
            text(font: "Inter", size: 7.6pt, weight: "medium", fill: ink-muted, tracking: 0.04em, ch-title),
            text(font: "Inter", size: 8.0pt, weight: "semibold", fill: slate-dark, pnum),
          )
          v(3pt)
          line(length: 100%, stroke: 0.45pt + rule-color)
        })
      }
    },
    footer: context {
      let cur-page = here().page()
      let starts-chapter = query(selector(heading.where(level: 1))).any(h => h.location().page() == cur-page)
      if not suppress-header.get() {
        let pt = current-part.get()
        let pnum = counter(page).display()
        block(width: full-w, {
          grid(
            columns: (1fr, auto),
            align: (left + bottom, right + bottom),
            if pt != "" { text(font: "Inter", size: 7.2pt, fill: ink-muted.lighten(20%), tracking: 0.03em, pt) } else { [] },
            if starts-chapter { text(font: "Inter", size: 8.0pt, weight: "semibold", fill: slate-dark, pnum) } else { [] },
          )
        })
      }
    },
  )

  set text(font: "Libertinus Serif", size: 10.2pt, fill: ink, lang: "en")
  show math.equation: set text(font: "New Computer Modern Math", size: 10.2pt)
  show raw: set text(font: "DejaVu Sans Mono", size: 8.6pt, fill: slate-dark)

  set par(
    justify: true,
    leading: 0.64em,
    spacing: 0.78em,
    first-line-indent: 0pt,
  )

  set heading(numbering: "1.1")

  // Chapter headings (Level 1): fresh page, full width, crisp architectural banner
  show heading.where(level: 1): it => {
    pagebreak(weak: true)
    v(0.15in)
    block(width: full-w, sticky: true, {
      if it.numbering != none {
        let num = counter(heading).display("1")
        text(font: "Inter", size: 9pt, weight: "bold", fill: cobalt, tracking: 0.10em, upper("Chapter " + num))
        v(0.25em)
      }
      text(font: "Inter", size: 19pt, weight: "bold", fill: slate-dark, it.body)
      v(0.35em)
      line(length: 100%, stroke: 1.0pt + slate-dark)
    })
    v(0.75em)
  }

  // Section headings (Level 2)
  show heading.where(level: 2): it => {
    v(1.1em)
    block(sticky: true, {
      text(font: "Inter", size: 12pt, weight: "bold", fill: slate-dark, {
        if it.numbering != none {
          text(fill: cobalt, counter(heading).display("1.1"))
          h(0.55em)
        }
        it.body
      })
    })
    v(0.35em)
  }

  // Subsection headings (Level 3)
  show heading.where(level: 3): it => {
    v(0.75em)
    block(sticky: true, {
      text(font: "Inter", size: 10pt, weight: "semibold", fill: cobalt, it.body)
    })
    v(0.2em)
  }

  // Figure caption styling
  show figure.caption: it => {
    set text(font: "Inter", size: 8.2pt, fill: ink-muted)
    strong(text(fill: slate-dark, it.supplement + " " + context it.counter.display(it.numbering) + "."))
    h(0.4em)
    it.body
  }

  // List spacing
  set list(indent: 0.8em, body-indent: 0.5em, spacing: 0.45em, marker: text(fill: cobalt, "▪"))
  set enum(indent: 0.8em, body-indent: 0.5em, spacing: 0.45em)

  body
}
