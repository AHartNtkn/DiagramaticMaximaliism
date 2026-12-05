# Chronological design ledger

## 01 — Scope read, before generic construction

Only the frozen guide, BRIEF.md, native.json and the generic discover.py were read. No private author note or sibling example was accessed. The source is the first selected case and is retained unchanged. The target is the release reading after every finite command word. Exact firmware identity in Question 1 is an additional required readback; the predictive quotient may not retain it. Commands are total. No failure state is needed.

Provisional explanation A: equality of the current release reading could justify restart substitution. The three queried starts M01, M05 and M04 all have release 1. Literal one-command checks follow. This hypothesis is tested, not endorsed.

```json
[
  {
    "state": "M01",
    "release": 1,
    "one_command": {
      "index": {
        "state": "M15",
        "release": 1
      },
      "exchange": {
        "state": "M03",
        "release": 0
      },
      "reverse": {
        "state": "M05",
        "release": 1
      }
    }
  },
  {
    "state": "M05",
    "release": 1,
    "one_command": {
      "index": {
        "state": "M14",
        "release": 1
      },
      "exchange": {
        "state": "M23",
        "release": 0
      },
      "reverse": {
        "state": "M01",
        "release": 1
      }
    }
  },
  {
    "state": "M04",
    "release": 1,
    "one_command": {
      "index": {
        "state": "M03",
        "release": 0
      },
      "exchange": {
        "state": "M02",
        "release": 0
      },
      "reverse": {
        "state": "M17",
        "release": 0
      }
    }
  }
]
```

Observation-only equality fails already: M01 and M04 both read 1 initially; index reaches M15 with reading 1 and M03 with reading 0. The one-command word index is shortest because the empty word agrees. M01 and M05 pass these one-command comparisons; that alone does not prove equivalence.

The native names are opaque identifiers; no numeric pattern or physical interpretation has been assumed. No substantive formula has yet been supplied by the designer.

Recorded UTC: 2026-12-05T16:24:53.166341+00:00

## 02 — Constructed predicates and failed independent-grid proposal

The unmodified frozen program terminates with six four-mode predictive classes. Its six new pair distinctions use only exchange and index. The strict partition refinement is 2 → 6; the second pass is stable. All generated predicates and pair witnesses are retained in discovery.json.

The designer deduplicates the generated witness words into the three-test family ε, exchange, index. Defining κ(s) = (release(s), release(exchange(s)), release(index(s))) gives these six codes; this deduplication and binary notation are additional designer work, not a step charged to the generic program.

```json
[
  {
    "q": 0,
    "states": [
      "M01",
      "M05",
      "M11",
      "M19"
    ],
    "test_code": "101"
  },
  {
    "q": 1,
    "states": [
      "M02",
      "M10",
      "M16",
      "M20"
    ],
    "test_code": "010"
  },
  {
    "q": 2,
    "states": [
      "M03",
      "M09",
      "M17",
      "M23"
    ],
    "test_code": "011"
  },
  {
    "q": 3,
    "states": [
      "M04",
      "M12",
      "M18",
      "M22"
    ],
    "test_code": "100"
  },
  {
    "q": 4,
    "states": [
      "M06",
      "M07",
      "M13",
      "M24"
    ],
    "test_code": "001"
  },
  {
    "q": 5,
    "states": [
      "M08",
      "M14",
      "M15",
      "M21"
    ],
    "test_code": "110"
  }
]
```

All three tests are necessary within this chosen family: a two-bit code has at most four values, whereas the verified quotient has six classes. The code is not a statement that the three bits update independently.

The only proper compatible relation has classes {q0,q1}, {q2,q3}, {q4,q5}. Each pair has complementary κ codes. The designer recognizes that its three classes can be described by which test bit differs from the other two: exchange, empty, and index respectively. This descriptive formula was personally supplied after inspecting generated memberships; its native check is all 24 code triples. No subject-specific controller concept was recognized or assumed.

Rejected proposal B: use that 3-valued compatible coordinate together with release as two independent axes. Every coordinate intersection is unique, but release does not update independently: q0 and q3 both read 1, while index(q0)=q5 reads 1 and index(q3)=q2 reads 0. The bijection alone is insufficient. Exhaustive enumeration confirms that there is no alternative pair of proper compatible coordinates. The figure will therefore use six distinct ports and joint native transition arrows, with no claim of independent axis updates.

Unsuccessful algebraic compression considered: reverse might be a simple reordering of the three κ bits. It is not first/third swapping: κ(q2)=011 would become 110 (q5), but reverse(q2)=q3 has code 100. Full bit complementation also fails: it would send q0 code 101 to q1 code 010, while reverse fixes q0. These guesses are abandoned; the reader uses the verified transition table and graph.

The patched input is an exact copy with release(M02)=1; all other values are unchanged. It is now submitted to the same frozen algorithm.

Recorded UTC: 2026-12-05T16:26:02.555310+00:00

## 03 — Executable provenance discrepancy and service-patch result

The original run read the generic engine before four refinement-witness provenance fields were added by the root agent. The patched output exposed this concurrent change. The discrepancy was reported immediately. Root confirmed that only witness metadata and checks of its dependency fields changed, not discovery, factor enumeration or counters. Original output is preserved as discovery-initial.json. The current engine is now frozen with SHA256 b2a4eafa3b0df1e516d7e29f8bdb74a5e5b509f4edf693f32a3d0fcc44ade75e; original handoff SHA256 reported by root: e30c853bf67c72115ced9bf1c6b625862c2075b9100a6758dbc79c13392929cd. I do not read root evidence files or private notes. Both inputs will be rerun against the frozen current engine.

An initial interpretation after seeing 24 singleton classes was that the repair needed a 24-port graph. This was corrected before figure production: the full coordinate search finds 34 exact products. The correction is retained here. The patched refinement sizes are 2 → 8 → 17 → 23 → 24, and all pairs of distinct modes are separated by native words of length at most four.

The patched action system has 30 compatible equivalences; there are 6 factors of shape 12×2, 12 of shape 8×3, and 16 of shape 6×4. A 6×4 grid minimizes r+c among retained shapes: 10 versus 11 or 14. This reduces stored axis-update entries to 30 rather than 33 or 42, with two coordinate lookups per command in every product. This cost does not break the tie among the 16 different 6×4 products. All 34 alternatives will remain available in the reader and certificate. The default is the first 6×4 factor in deterministic certificate order, an explicit display choice rather than a uniquely inferred concept.

Recorded UTC: 2026-12-05T16:27:34.668346+00:00

## 04 — Finished figures, verification and rendering limits

The original figure uses three command panels with identical q positions, avoiding every edge crossing. A two-headed segment abbreviates a verified reciprocal pair; loops denote fixed predictive classes. The patch figure uses mode-labelled intersections and exact independent axis tables. All 34 alternatives were generated as separate SVGs and embedded in the interactive reader. The 16 minimum-axis-table ties are retained as a printed relation catalogue.

The exact verifier passes: 72 native transition equations and 24 observation equations in each model; 720 original and 13,248 patched native predicate-clause checks; 276 compact-code comparisons; all 18 original graph transitions; 816 patched cell checks; 1,128 axis-entry checks; 2,448 coordinate transition equations across all 34 products; 816 product decoder equations; 37 readback executions; and two independent native partition comparisons. Full construction closure verification is rerun by the frozen engine.

Implementation defect retained: the first artifact-verifier run used the field name equivalence_classes instead of the delegated checker's actual field partition, raising KeyError before writing its verification report. The field lookup was corrected; no mathematical result changed. The initial builder emitted a Python invalid-escape warning in an HTML-script escape; the string was made raw and the output rebuilt.

Inkscape successfully rasterized both principal SVGs, and the designer inspected them. Figure text is at least 10.0063 pt; original port edge separation is at least 16 mm; every patched factor has at least 4 mm edge separation (default F18: 6 mm). All coordinates and labels are machine checked.

The local Chromium launcher lacks its executable and the configured Playwright browser binaries are absent. Thus HTML browser pagination was not rendered or measured. Root explicitly advised retaining this limitation rather than spending further time on absent browsers. The HTML declares four A4 landscape main pages plus two dictionary pages and minimum 10-pt text; paragraphs were shortened conservatively while complete mathematical details remain in PROPOSAL.md and certificates. No claim of measured browser fit or human usability is made.

Recorded UTC: 2026-12-05T16:36:00.287677+00:00

## 05 — Seal before author-note reveal

Final native and graphical verification passed after the final rebuild. Reader, mathematical proposal, separate answers, code, both discovery certificates, all 34 factor SVGs, the initial output and this ledger are now sealed. No private author notes have been read. Root will run the separate blinded reader and any author comparison only after this seal.

Sealed UTC: 2026-12-05T16:36:34.056147+00:00
