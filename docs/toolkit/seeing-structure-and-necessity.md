# Make a pattern visible and show what makes it necessary

## Show where measurements disagree

Suppose a report from A to B says B's weight equals A's weight times a positive factor. Two routes to the same name should then give the same weight. Choose reference routes in a spanning forest using the names and connections alone. In logarithmic coordinates the multiplication along a route becomes addition of lengths. Start each report arrow at its source's reference position, give it the signed length of its logarithmic factor, and align the target references in each column. Now an endpoint off the reference reveals a discrepancy. Follow its report and the return route in the forest to recover an exact mathematical witness. All reports undergo the same drawing operation.

Try the [four-name figure](../../tools/ratio_patterns/four-names.svg). Its arrows printed in the B-to-C and C-to-B cells end off the reference. The two cells represent the same measurement. Combining the reports B→C, C→A and A→B yields a product of 4 × 1/4 × 2 = 2. That product would have to be one if all three reports were exact. The closed traversal identifies a conflict. Which individual report should be corrected needs further evidence.

Supply the names and one report per unordered pair in the [example format](../../tools/ratio_patterns/four-names.json). Run from the repository root with Python, Pillow and the DejaVu Sans font. The program draws every report, reads the resulting PNG pixels, and returns exact products for detected displacements.

```bash
python3 tools/ratio_patterns/draw.py tools/ratio_patterns/four-names.json /tmp/ratio-view
```

Change the B-to-C report from 4 to 2. All endpoints now meet their target references and the output has no conflicting cycle. This renderer uses integer powers of two and a reserved cell width; a displacement that does not fit requires a different physical scale or representation. The ideal raster reader assumes the original pixel grid and distinguishable endpoint and reference pigments. On this four-name page it reads 571,520 pixels. Comparing the rational reports directly can settle the same question with much less work. The display provides the distribution and location of the discrepancies. It makes no measured claim about the time a person would need to notice them.

When raw scores generated the reports by rounding a score difference, the rounding residual of each individual score supplies a further order. In the [interactive comparison](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q193/generated/Q193-gallery.html), the registered view groups 15 disagreeing pairs between sets of five and three names. Choose alphabetical order and the same 15 pairs still disagree, but the rectangular grouping disappears. Independently translate the arrows and the loss of registration can hide a genuine discrepancy or suggest a false one. Selecting a cell reveals the three original ratios so a reader can check the product. The grouped order requires access to the source scores. A report-only brief supports the alignment comparison. For arbitrary rational reports a small exact discrepancy can disappear below pixel resolution. Aligned binary digits of the two integer cross-products permit exact checking with a bit-length cost. [Proof, access assumptions and costs](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q193/Q193-resolution.md)

## Show why a witness must exist

A labelled operation can exhibit a witness on one specimen while the claim concerns every legal operation. For a permutation constrained by power laws, draw what a counterexample would have to contain. If a positive iterate of the operation is the identity, every component is a cycle. Each cycle length divides every stipulated power. Conversely, any collection of those lengths summing to the population is realized by a permutation. A state returns after e steps exactly when its cycle length divides e. Boolean combinations of return conditions can be tested on each length in the same way.

Give each lawful **witness-free** cycle a segment of its length and one unit of total space per state. Can these segments fill the space exactly? A full packing constructs a counterexample. If every placement leaves an unfillable remainder, every legal operation has a witness. Exhausting the legal remainders, or giving a valid common-divisor obstruction, supplies the warrant for the universal statement. A label that happens to witness the specimen need never be distinguished.

For a five-state specimen take the cycle (0,1,2,3) and fix 4. Under the law that the fourth iterate is the identity, the allowed lengths are 1, 2 and 4. Filling five units with witness-free lengths 2 and 4 is impossible, so every allowed operation fixes some state. Under the twelfth-power law, the same specimen remains legal and a segment of length 3 becomes available. A 2-cycle and a 3-cycle now fill five units without a fixed point. Under the twenty-eighth-power law, every allowable length at five states was already allowed by the fourth-power law, so the first inference survives.

Run all three interpretations on the [same labelled specimen](examples/permutation-scopes.json):

```bash
engine=archive/docs/research/responses/incorporated/bundle-28d9e1b/Q182
python3 "$engine/q182_scope_geometry.py" --compile docs/toolkit/examples/permutation-scopes.json --output /tmp/scope-claims.json --reader-data /tmp/scope-segments.json
```

The reader data contain the allowed segment lengths, which have witnesses, and the legal choices at each remaining length. In the [operable thirteen-state figure](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q182/Q182-03-reader.html), switch scope while retaining the specimen. Try packing 13 with witness-free segments under each scope. The figure computes which moves remain available. A universal claim about two separate existential observations may need two different witnesses. For a common witness, apply the conjunction at each cycle length before deciding which segments are witness-free.

The cycle classification and population count justify the construction. Unit length for one state, straight segments and end-to-end concatenation realize that count on a chosen medium. Applying this reasoning to another type of law would require a complete native description of its witness-free cases and a way to make their admissible combinations inspectable. [Scope theorem and countermodels](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q182/Q182-03-resolution.md)

## One assignment problem, two different things to draw

Give each request one permitted token, with no token used twice. If the purpose is **to construct an assignment or show why none can exist**, draw every request and token, including isolated ones. Mark provisional assignments. Direct each unselected permission from request to token and each selected permission from token to its current owner. These directions matter because choosing an occupied token displaces one particular request. Start from an unassigned request and follow the arrows. Reaching a free token gives a route along which the choices can be reversed. The original request becomes assigned and every displaced owner receives a replacement.

If the search cannot reach a free token, inspect everything it reached. All permitted neighbors of its reached requests are among the reached tokens. Those tokens are owned by exactly the reached requests other than the starting one. This gives a deficit of one. The same argument covers every finite permission table, so the claim that every request subset has at least as many neighbors as requests guarantees a full assignment. The construction assumes that provisional choices can be changed and that the table is available when making them. Download the [four-request editor](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q182/Q182-04-reader.html) and open it locally. **Load unfamiliar A1**, begin the search, expand it until a free token is exposed, and reverse the route. Three previously assigned requests change tokens. [Proof and access assumptions](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q182/Q182-04-resolution.md)

If the purpose is **to find a small visible reason for failure without a suggested location**, a different arrangement works when job neighborhoods are nested. Sort the job rows by inclusion and the worker columns by the first row that admits each worker. This uses native permissions before testing feasibility. An unmarked rectangle then exhibits absent permissions. The reader must work out what those absences imply. Four jobs excluded from five of eight workers have at most three workers between them. An empty rectangle of equal height and available-worker count can be inconclusive. In the [eligibility figure and ordinary-order control](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q193/generated/Q193-02-gallery.html), record the location and your interpretation separately; the next task asks for a minimum repair and a new assignment count.

In that example the twenty required absences are available in one blank rectangle. In ordinary name order the same certificate needs sixteen blank rectangles. The reader already knows the exhaustively listed names, the meaning of a dot, and the requirement of distinct assignments. A formal reader segments the raster, reads the glyphs, searches eligible regions and tests their consequences by finite-function reasoning. It scans the full page in both orders. The sixteen-to-one comparison measures the number of homogeneous rectangular selections; it gives no measurement of human search time or an advantage over directly comparing neighborhood sizes. [Reader assumptions and exact comparison](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q193/Q193-02-resolution.md)

Try the two constructions on a fresh source. The example below needs Python 3 and Pillow; the included fonts calibrate the raster reader. It draws the nested order and checks the formal interpretation against the constructive search.

```bash
bundle=archive/docs/research/responses/incorporated/bundle-7d371e0
PYTHONPATH="$bundle/Q182:$bundle/Q193" python3 - <<'PY'
from pathlib import Path
from q182_matching import solve_matching
from q193_02 import Native, draw_figure, interpret_regions, matrix, nested_order, read_raster

jobs, workers = tuple("ABCDEFGH"), tuple("12345678")
for third_size in (2, 3):
    sizes = (2, 2, third_size, 4, 5, 6, 7, 8)
    pairs = frozenset((j, w) for j, d in zip("ADFBCEGH", sizes) for w in "72518364"[:d])
    native = Native(jobs, workers, pairs).validate()
    rows, cols, _ = nested_order(native)
    stem = Path(f"/tmp/eligibility-{third_size}")
    draw_figure(native, rows, cols, stem)
    page = read_raster(stem.with_suffix(".png"), jobs, workers)
    interpretations = interpret_regions(page)["interpretation"]
    certificates = [x["rectangle"] for x in interpretations if x["result"]["claim"] == "no_distinct_assignment"]
    result = solve_matching(matrix(native, jobs, workers), len(workers))
    print(result["status"], certificates)
PY
```

In the first figure the three jobs A, D and F can use only workers 7 and 2. A single blank rectangle witnesses the deficit. In the second, F can also use worker 5. The search constructs a full assignment, and no blank rectangle certifies impossibility. On nonnested permissions the augmenting-route argument still applies; the nested-order rule has lost its premise.

## Select a proof figure for a finite quantified claim

Start with finite domains, a quantifier prefix specifying what the chooser can observe, and a conjunction of tables of allowed tuples. Existential choices may use earlier universal observations. The planner uses exact finite operations to choose among case panels, shared-coordinate joins, independent products and quantified fibres. A join forces two obligations to use the same native values. A case panel makes explicit whether the reader owes every branch or can select one. The selected figure supports local checks and recovery of a strategy or counterstrategy. It minimizes a specified table-record charge inside this grammar. Individual examples may have shorter direct symbolic proofs.

The [two-signal source](examples/signal-parity.json) requires a reply bit c to equal the parity of two independently given signal bits a and b. Run the following commands from the repository root.

```sh
engine=archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q182
python3 "$engine/q182_synthesis.py" --compile docs/toolkit/examples/signal-parity.json --output /tmp/parity-plan.json --reader /tmp/parity-reading.json --repair
python3 "$engine/q182_render_v3.py" /tmp/parity-reading.json --out /tmp/parity
```

Open `/tmp/parity-reader.html`. With a=1 and b=0, the permitted reply is 1. With a=1 and b=1, it is 0. Keeping the same four allowed triples, move the existential choice of c before the universal observation of b in the source prefix. Either fixed reply now fails for one value of b; the figure gives a counterstrategy. Releasing b before c restores the proof. The executable accepts at most four variables, five atomic tables and three values per domain. All domains must be finite, enumerated and nonempty. Its [soundness and coverage theorem](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q182/Q182-05-discovery-theorem.md) explains the complete finite case fallback. A general claim or a source without a supplied finite relation can still need a different proof principle and a different visual operation.
