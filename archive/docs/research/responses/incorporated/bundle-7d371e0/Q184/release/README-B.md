# Corrected operating instructions — post-encounter release

This guide corrects the export-copies rendering statement. Commands and relative paths below are interpreted from the instrument-b directory. The executable is unchanged. The original instructions actually received before the reader chose its question remain at instrument-b/README.md; this corrected wording receives no credit in the historical encounter.

# Literal Rails: instrument B

This is an executable instrument for one fixed native operation table. Begin by
opening the delivered initial PNG, session/frames/frame-0001.png. You receive
the public native signature, its declared laws, literal queried records, a
ledger of requests, and these actions before choosing an inquiry.

No native question is assigned. A view is a choice of operation and varying
argument position, with the other argument fixed when the operation is binary.
All values are obtained through the supplied literal evaluator. Unknown cells
remain unknown.

## Reading a figure

Each panel prints one complete ordered record per native varying-input name.
Quotation marks delimit native names and operation names; they are typography,
not additional native labels. Every record retains its operation, argument
order, and result. A question mark denotes a cell that has not been observed.

The line from a record ends at that record's result name on the panel's right
rail. Every panel uses the same native-name order on its input rows and result
rail. A native name has one fixed color throughout the instrument. Color is
redundant with the printed name.

Equal printed native names denote the same native element. Line crossings,
distances, slopes, adjacent rows, and nearby marks assert no further
mathematical relation. The initial order is the public signature's nominal
order. It does not assert numerical, algebraic, or geometric order.

Full-record copies appear below the comparison panels. A trace prints the
entire source record and the entire destination record, and states the exact
identity of the source result and a selected destination argument. A trace to
an unobserved destination still prints a question mark. It performs no query.

Reader annotations are labeled as text rather than native records. An
annotation does not become a queried fact or a checked theorem merely because
it appears in a figure.

## Running the instrument

Run commands with Python 3. The only extra renderer is the installed Inkscape
executable. No browser or renderer programming is needed. Commands work from
any working directory when the full path to instrument.py is used. The default
session is the session directory beside instrument.py; the global --session
option selects an existing copied session when necessary.

These commands are immediately runnable from this directory:

~~~sh
python instrument.py status
python instrument.py --help
python instrument.py verify
python instrument.py replay session/frames/frame-0001.json --out replay/initial
~~~

The status command prints the exact native names, operation names, arities,
declared laws, current views, and access counts without printing cell values.
For argument syntax, every action has its own help; for example:

~~~sh
python instrument.py set-view --help
python instrument.py copy --help
python instrument.py follow --help
python instrument.py observe --help
~~~

The native names and operation names supplied to actions must be the exact
strings in status. Quote names in the shell when necessary. User-chosen view,
copy, and trace identifiers are separate from native names.

Every material action requires --note followed by a short account of what
prompted it. State-changing actions save their parameters and produce a new
SVG and PNG. The printed Figure path is the newly saved drawing. Earlier
frames are retained. The export-copies action writes and logs the complete
records but does not render a frame; use render afterward if a frame is wanted.

## Delivered actions and native-access effects

| Action | Parameters | Delivered effect | Native access |
| --- | --- | --- | --- |
| status | none | Print native signature, current settings, counts and local identifiers. | None. |
| render | --note | Save the current comparison, full-record copies, traces and annotations. | None. |
| add-view | identifier, --operation, --vary 1 or 2, --anchor for a binary operation, --note | Add a juxtaposed panel using any native operation and legal argument position. A unary panel uses --vary 1 and omits --anchor. | None. |
| set-view | same parameters as add-view | Replace that panel's operation, varying position, and fixed argument. | None. |
| remove-view | identifier, --note | Remove a panel. At least one must remain; remove traces naming that panel first. | None. |
| order | every native name once, --note | Apply one complete native-name permutation to every panel's input rows and result rail. | None. |
| highlight | view identifier, zero or more native names, --note | Emphasize those input rows and their lines. An empty name list clears the emphasis. | None. |
| observe | --operation, --args followed by ordered native arguments, --note | Acquire the specified native cell and redraw. | One request if unknown; a cached read otherwise. |
| observe-view | one or more view identifiers, --note | Acquire the union of unknown cells in those complete views and redraw. | One request per distinct previously unknown cell. |
| observe-file | path to a JSON request list, --note | Acquire the specified unknown native cells and redraw. | One request per distinct previously unknown cell. |
| copy | copy identifier, --view and --input, or --operation and --args; --note | Copy one complete observed native record into the figure. A copied record retains source, operation, ordered arguments and result. | None; an unobserved cell cannot be copied. |
| remove-copy | copy identifier, --note | Remove that displayed copy; earlier frames retain it. Remove its traces first. | None. |
| follow | trace identifier, --from-copy, --view, --note | Trace the copied result to the identical name in the destination view's varying argument position. Print both full records. | None; an unknown destination remains unknown. |
| trace | trace identifier, --from-copy, --to-copy, --argument 1 or 2, --note | Trace an identical source result and selected argument of another copied record. Reject unequal native names. | None. |
| observe-follow | trace identifier, --note | Acquire the destination record of an existing follow trace. | One request if unknown; a cached read otherwise. |
| remove-trace | trace identifier, --note | Remove a displayed trace while retaining prior frames. | None. |
| annotate | --kind, --text, --note | Persist reader text with timestamp, evidence digest and observed-cell count. The latest four annotations appear in the figure; all remain in the log and states. | None. |
| export-copies | --out, --note | Write all displayed copies as complete literal JSONL records for reuse. | None. |
| replay | saved frame JSON, --out output stem | Draw that saved state from its accompanying observation snapshot. It does not use the live table or the current session. | None. |
| verify | none | Check frozen author-file hashes and saved observation-snapshot hashes. | None. |

The observation actions also accept --repeat. This deliberately sends known
cells to the native evaluator again. Every repeated request is charged. Without
--repeat, known cells are read from the literal cache and cache use is logged.
Duplicates within a single requested batch are reduced to one request for that
cell, including when --repeat is present.

The request-file format is a JSON list. Each entry has exactly operation and
args, where args is the ordered list of one or two native names. The evaluator
returns literal JSONL records with exactly source, operation, args, and value.
Complete request files actually used are retained under session/acquisitions.
They can serve as editable input files without requiring a new renderer.

If a view that an existing follow trace names is changed, that trace follows
the same copied result into the new view's varying argument position. Its
destination operation and ordered arguments are printed again. The previous
trace drawing remains in its earlier frame.

## Access, information, and mathematical work

The fixed native table is the subject. The public schema and its declared laws
are available in session/native-schema.json. The original construction of the
table is withheld during the encounter. Do not inspect the custodian's private
files or another encounter's work.

The role is permanently reader_b. Its allowance is 256 requested native
cells, including the author's initial acquisition, repeated requests, and
requests that error. The role's allowance is combined across both sources;
this instrument sends only source B requests. The exact evaluator contract is
the accompanying ../sources/ACCESS.md, whose bytes and public commitments
are included in the designer freeze. The initial batch is the frozen union of four views: the
first declared binary operation, each possible varying argument position, and
each of the first two declared native names as the fixed argument. This union
has 4n - 4 cells for n native names and is at most 60 cells in the method's
8–16-element scope. The exact selected cells were saved before any evaluation.

Ordinary use goes through this instrument so its ledger records all requests.
Do not reset the role or reset an allowance. A direct evaluator call, if used,
must use reader_b and must be recorded separately; the instrument's local
counter cannot infer calls made outside it. The custodian's allowance remains
authoritative.

You may use arbitrary native mathematics, ordinary algebra, exact finite
reasoning, symbolic notes, and external verification code. Any recalled
specialist theory, new notation, additional graphical convention, or new
renderer must be disclosed as your contribution. Such work is not a
pre-delivered graphical capability.

Record your own first observation, inquiry, competing possibilities, and what
evidence would change your conclusion. Before a decisive unobserved native
evaluation or proof check, record a concrete prediction. The annotate action
accepts kinds observation, question, prediction, alternative, criterion,
conclusion, limitation, and recognition. A prediction annotation is saved with
the evidence digest and timestamp before any subsequent query. Its type does
not imply that the prediction is correct.

## Exact scope of the delivered design

The ready actions provide arbitrary unary displays; binary slices with either
argument varying; any native fixed argument; arbitrary juxtaposition of
panels; global native-name reordering; record emphasis; complete record
copying and export; exact result-to-argument traces; new or repeated literal
observations; reader annotations; and offline drawing replay.

The instrument does not automatically evaluate a user-defined expression,
derive theorems from declared laws, perform symbolic search, compute a
classification, or introduce a new graphical encoding. Simultaneously varying
both binary inputs within one panel is not a supplied panel type. These would
require new mathematical work, new design, or both. They must be logged
separately and cannot be credited to the delivered actions.

## Evidence and reproduction files

- instrument.py, this document, and DESIGN-RATIONALE.md define the delivered
  design.
- session/designer-freeze.json hashes those author files, the signature,
  configuration, initial state and initial request list before the first query.
- session/initial-artifact-seal.json hashes the actual initial PNG, SVG, frame
  state, evidence snapshot, and designer freeze before layout inspection.
- session/acquisitions retains each actual request, literal native response,
  command and process output.
- session/observations.jsonl is the accumulated literal evidence, including
  repeated responses when deliberately requested.
- session/actions.jsonl records actions, reasons, exact submitted cells,
  separate cache use, acquisitions, annotations, timestamps and render hashes.
- session/states retains every revised view state.
- Each session/frames/frame file group retains JSON state, the exact literal
  observation snapshot used, SVG, and PNG.

To replay a saved frame, keep its JSON and matching observations JSONL
together. The replay command uses those files, the supplied Python code, and
Inkscape. It issues no evaluator requests. Rendering does not change the
mathematical evidence.

The author-only prepare, freeze and initial commands create the delivered
state. They are not reader reset actions. Do not use them to begin another
reader_b allowance.
