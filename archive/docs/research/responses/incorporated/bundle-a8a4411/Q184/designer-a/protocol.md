# Designer A — frozen pre-value choices

## What the schema tells me

The twelve strings `a00` through `a11` name distinct elements. Their suffix order supplies a placement convention, not a mathematical order. The signatures supply a binary function `compose : A × A → A` and a unary function `inverse : A → A`. The declared associative law, identity law with `a00`, and two inverse laws are substantive mathematical information. They already force consequences even before table access.

I recognize these as group axioms and recognize familiar concepts including powers, element order, commuting elements, cyclic generation and subgroups. I have not selected one of these as the inquiry. I will not treat consequences of the declared laws alone as a newly discovered source-specific fact, use a classification of groups of order twelve, or use a derived feature to choose or draw initial records. Any recognized idea subsequently used will be attributed and its needed claims derived.

## Input-only batch and budget

For each operation, lexicographically order its input tuples by the identifier strings, and take the first half: 72 compose inputs, six inverse inputs. Allocate the 24-cell cap by sorting operations by the size of that half-domain, breaking any tie by operation name; admit each prefix until the budget is spent. Thus the exact initial batch is inverse(a00) through inverse(a05), then compose(a00,a00) through compose(a00,a11), then compose(a01,a00) through compose(a01,a05). The requests are serialized by `initial_requests()` to `requests_initial.json` before query execution.

This allocation costs 24 evaluator requests and leaves 104 of the 128-cell investigation budget. Selecting by a returned result, an equality test, a rank, an invariant, or a score is forbidden for this batch.

## Sheet construction fixed without values

The sheet has panels for the two fixed first compose arguments inspected by this prefix, followed by inverse. In each panel, twelve input marks and twelve result marks occupy the same increasing identifier positions. A queried record supplies only the literal endpoint name of an arrow from its argument mark to its result mark. The fixed compose argument appears in the panel heading. Literal result names are repeated beneath their input positions to permit checking crossing arrows. Uninspected input positions are marked `?`; whole uninspected compose rows are explicitly named. No output selects a panel, coordinate, line style, subset or extra computed annotation.

Arrow incidence means a native input/result relation, not a new binary operation. All copies bearing one identifier denote the same native element. Crossings without a named endpoint mean nothing algebraic. Neither horizontal order nor slope has declared meaning.

## Inspection boundary

The initial script freezes this file, the reader-only page, itself, the schema extract and the exact requests before it invokes the evaluator. The script renders directly from the unprinted JSONL, saves SVG and an Inkscape PNG, then saves hashes. The designer stops without opening JSONL, SVG, PNG or any native-value summary. The first substantive value inspection, after the root authorizes it, is `view_image(initial.png)`.

## Costs not hidden by the cell count

Schema reading, recognition, batch allocation, choosing tracks and geometry, preparing legend and reader moves, writing and executing the renderer, visual reading, proof and any later revisions are investigator work. Their wall time and cognitive effort are not claimed bounded by 24 or 128. Rendering reads cached records for drawing, but its native acquisition cost is exactly the requested-cell count. Later cached reads, derived calculations, revised figures and external review will be itemized separately. Source generation is a separate phase.
