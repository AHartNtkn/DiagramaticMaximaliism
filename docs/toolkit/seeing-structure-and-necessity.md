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
