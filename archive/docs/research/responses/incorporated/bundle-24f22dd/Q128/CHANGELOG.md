# Q128-03 implementation and verification corrections

The frozen method remains SHA-256
0adf095d65081a8ddc5a5c15b5d9ce120793a10d03b7320a24e445d1922b6fd9.
The compiler sealed before fresh-source inspection remains SHA-256
689f868911d68580b025de744f6d79be52c4d8b2f1d711fe319388e4fbfeff6f.
The four native-selection commitments remain byte-identical to
fresh/SELECTION-COMMIT.json. No correction below changed that contract,
the compiler, or the committed native inputs.

## Independent checking

The independently implemented reference checker was aligned with the exact
frozen string schema: empty field names are valid distinct strings, and
duplicate rows in a constraint table have ordinary set semantics. This
removed extra validation restrictions from the checker without weakening
the producer's native meaning.

The verifier checks complete families, all optimum ties, native-coordinate
equality links, false alternatives, witness bindings, paths, work counts,
and every pin context. Mutations include omission and corruption of these
claims. Pin deletion reconstructs from the retained complete base relation;
selection tests preserve joint native assignments.

## Rendering and interaction

- Replaced a DOM convenience method unavailable in the installed QtWebEngine
  version with a portable child-removal loop.
- Made selection-ring visibility explicit so the Inkscape PNG exports and
  browser SVG rendering agree.
- Removed a duplicate complete witness scan when positioning selection
  markers. The current decoded row bindings are reused. The displayed
  operation label says “endpoint scan”; DOM traversal, marker placement,
  and route materialization are separate work.
- Added a reversible, subject-independent key formatter. Ambiguous string
  keys use JSON escapes; hazardous spaces are written as explicit Unicode
  escapes to survive SVG whitespace processing. Tuple keys use structured
  JSON arrays. Thirty strings and five tuples are checked through SVG XML.
- Restricted the advertised interactive UI scope to the two committed
  fresh cases. The complete reusable input interface is the Python API;
  the demonstration's empty-option pin control is not an arbitrary-source
  form parser.
- Figure 4 consumes the generic compiler's plan_edits arguments and records
  their derivation work. Its rows are possible edit witnesses, not history.

## Cost and comparison corrections

- Distinguished one logical witness-row selection from three physically
  drawn selection rings. The witness-board construction has three focus
  frames and three selection rings.
- Counted every repeated explanatory table and all cached route boards.
  The final demonstration has 693 relation sites: 405 static, 135 interactive
  endpoint, and 153 cached-route sites.
- Reused the identical native value alphabet's single six-bit packed
  decoder; an earlier repeated-decoder accounting would overcharge it.
- Allowed the direct table baseline to reuse the supplied replacement
  relation with zero newly written native-value entries.
- Distinguished cold complete-bit scans from a direct native-value reader
  that tests pinned columns first.
- Added the generic characteristic-vector comparison, including its stronger
  pin-directed address reader, and its actual sixth figure. Both use the
  same 27-bit endpoint code. This is a broader encoding grammar, not a
  retroactive enlargement of the frozen native-chart optimum.
- Added supplied native ultrametric predicate and parametric-generator
  baselines, including their conformance audits, mathematical recipe credit,
  and separately checked native-step routes.

The replay reports identify exactly which mathematical, rendering, and
actual-browser gates ran. SHA-256 commitments verify bytes; they are not
external attestations of chronological secrecy.
