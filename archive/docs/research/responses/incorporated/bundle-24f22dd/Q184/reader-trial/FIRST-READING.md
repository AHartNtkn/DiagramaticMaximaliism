# Q184v2 — unchanged first reading

## Scope and provenance

This record was made before any native-source or author-answer comparison. It records a software reader's results, not measured human perception.

Sources read:

- `designer/A-READER.html` for meanings, allowed readings, and tasks.
- `designer/B-READER.html` for meanings, allowed readings, and tasks.
- All six PNGs in `designer/rendered/`, each displayed with `view_image`.

**Source-exposure disclosure:** the initial page read printed raw HTML. The output therefore displayed portions of the pages' embedded visible SVG markup, including drawing coordinates, and was truncated. I then extracted page prose while excluding SVG, style, and script elements. I did not open a standalone SVG. All relationships described below were read from the displayed PNGs; the initial SVG exposure means this must not be described as a strictly image-only reading. I inspected no native source, author answers, designer proposal, code, data, certificates, other reader notes, or sealed-author material. Exact arithmetic below used only numbers transcribed from the allowed pages and images.

All needed labels and numbers in the six PNGs were legible. A1 has a rule/image inconsistency, recorded explicitly below; I do not silently resolve it.

## A1 — products and local replacement

Source marks: `A-pair-worksheet.png` has three panels headed `u = p`, `u = q`, and `u = r`. Within each panel a stroke is labeled by a matrix ID and ends at one of the right marks labeled `p`, `q`, and `r`. Its footer says to compare `k(A)` with `u(B)` and return zero if equal. The page explains that a stroke denotes the pair `(u,k)`, not an action arrow.

The task-relevant strokes give:

| ID | Left endpoint label u | Right endpoint label k |
|---:|:---:|:---:|
| 12 | p | r |
| 1 | q | p |
| 2 | q | q |
| 3 | q | r |
| 5 | r | p |
| 10 | r | q |
| 8 | p | q |

### Reading by endpoint labels

For `12·1·5·10`, the adjacent comparisons are:

1. The right `r` endpoint of stroke 12 differs from the left `q` endpoint of stroke 1.
2. The right `p` endpoint of stroke 1 differs from the left `r` endpoint of stroke 5.
3. The right `p` endpoint of stroke 5 differs from the left `r` endpoint of stroke 10.

None agrees. Retain the first left endpoint, `p`, and the last right endpoint, `q`. In the `u = p` panel the stroke ending at `q` is labeled **8**, so this reading gives **12·1·5·10 = 8**.

For each candidate second factor, all three comparisons are:

| Second factor | k(12) versus u(second) | k(second) versus u(5) | k(5) versus u(10) | Result by endpoint labels |
|---:|---|---|---|---:|
| 1 | r versus q: unequal | p versus r: unequal | p versus r: unequal | 8 |
| 2 | r versus q: unequal | q versus r: unequal | p versus r: unequal | 8 |
| 3 | r versus q: unequal | r versus r: equal | p versus r: unequal | 0 |

Thus **only replacement 3 forces zero under the endpoint-label rule printed on the PNG**. The decisive marks are the right `r` of stroke 3 and the left `r` of stroke 5.

### Conflict with the page's height rule

The A page's allowed reading instead says to compare heights and asserts that the three heights denote `p,q,r` in the same order in every panel. In the supplied PNG, all three **left** marks—labeled `p`, `q`, and `r`—lie on the same middle horizontal level. The right marks have `p` at the top, `q` in the middle, and `r` at the bottom. Thus equal height is not equivalent to equal endpoint label in this image.

Applying the page's height comparison literally to this PNG changes the replacement decision:

- The right endpoint of 12 is at the bottom; each candidate's left endpoint is in the middle. These heights differ.
- For second factor 1, its right endpoint is at the top while the left endpoint of 5 is in the middle. They differ.
- For second factor 2, its right endpoint and the left endpoint of 5 are both in the middle. They agree, although their labels are `q` and `r`.
- For second factor 3, its right endpoint is at the bottom while the left endpoint of 5 is in the middle. They differ, although both labels are `r`.
- The right endpoint of 5 is at the top and the left endpoint of 10 is in the middle, so the final comparison differs in all three cases.

Consequently the literal height reading returns **8, 0, 8** for replacements **1, 2, 3**, whereas the PNG's endpoint-label reading returns **8, 8, 0**. The original word gives 8 under either reading. The replacement task has no single consistent answer across the page's height instruction and the supplied PNG without choosing which rule governs.

## A2 — arbitrary factors

Source marks: `A-action-worksheet.png` has cards labeled 0 through 15. Each segment joins a left input mark to a labeled right output mark. The page directs a trace through factor cards from right to left, separately for `p` and `q`; a zero result stays zero without a drawn segment.

### 7·11·14

The visible traces are:

| Starting input | Card 14 | Card 11 | Card 7 | Final output |
|:---:|:---:|:---:|:---:|:---:|
| p | p → r | r → p | p → q | q = (0,1) |
| q | q → p | p → r | r → p | p = (1,0) |

Each arrow in this table denotes a traced segment on the named card, not a crossing between segments. The two final outputs give `(a,c) = (0,1)` and `(b,d) = (1,0)`. The page's ID rule yields `8·0 + 4·1 + 2·1 + 0 = 6`.

**Prediction: 7·11·14 = 6**, with matrix `[0 1; 1 0]`. Card 6 visibly sends `p` to `q` and `q` to `p`, agreeing with the reconstructed ID.

### 12·7·1·14

The visible traces are:

| Starting input | Card 14 | Card 1 | Card 7 | Card 12 | Final output |
|:---:|:---:|:---:|:---:|:---:|:---:|
| p | p → r | r → q | q → r | r → 0 | 0 |
| q | q → p | p → 0 | 0 stays 0 by the page rule | 0 stays 0 by the page rule | 0 |

Both final pairs are `(0,0)`. The reconstructed ID is **0**.

**Prediction: 12·7·1·14 = 0.**

### Why A1 is insufficient

Cards 7, 11, and 14 each show three different nonzero outputs for the three nonzero inputs. None has the unique nonzero zero-input `k` required by A1, and none has the single nonzero output `u` required by A1. Those IDs are also absent from A1's nine strokes. The tasks therefore require their input-to-output segment relations supplied in A2.

## B1 — boundary injection and energy

Source marks: `B-boundary-pair-worksheet.png` labels each row by its two boundary vertices and an integer numerator. The header specifies a common denominator of 20874. Filled endpoint marks select `S = {0,2,10}`. The page supplies `q(i) = Σ(j ≠ i) g(i,j)(s(i) − s(j))` and the one-selected-endpoint rule for the binary boundary assignment.

### Selected-set injection

Exactly nine rows have one filled and one unfilled endpoint:

| Unordered boundary pair | Printed numerator | Filled endpoint |
|---|---:|---:|
| {0,1} | 21306 | 0 |
| {0,9} | 9720 | 0 |
| {0,11} | 25938 | 0 |
| {1,2} | 44772 | 2 |
| {1,10} | 3366 | 10 |
| {2,9} | 12376 | 2 |
| {2,11} | 4137 | 2 |
| {9,10} | 54861 | 10 |
| {10,11} | 63810 | 10 |

The omitted rows have either two filled endpoints (`{0,2}`, `{0,10}`, `{2,10}`) or two unfilled endpoints (`{1,9}`, `{1,11}`, `{9,11}`).

The selected numerators sum to

`21306 + 9720 + 25938 + 44772 + 3366 + 12376 + 4137 + 54861 + 63810 = 240286`.

**Prediction:** total injection through `S` is

`240286 / 20874 = 120143 / 10437`.

Under the equality supplied in the reader page, this is also the total `Σ c_e (temperature difference across e)^2` over the 18 native edges for the binary assignment `(1,0,1,0,1,0)`.

### q(0) for the rational boundary tuple

The page fixes boundary order `(0,1,2,9,10,11)`. For `(2,−1,3/2,0,4/3,−2)`, the five rows incident to 0 supply:

| Other boundary j | Printed numerator for g(0,j) | s(0) − s(j) | Numerator contribution |
|---:|---:|---:|---:|
| 1 | 21306 | 3 | 63918 |
| 2 | 6804 | 1/2 | 3402 |
| 9 | 9720 | 2 | 19440 |
| 10 | 864 | 2/3 | 576 |
| 11 | 25938 | 4 | 103752 |

Therefore

`q(0) = (63918 + 3402 + 19440 + 576 + 103752) / 20874`

`= 191088 / 20874 = 31848 / 3479`.

**Prediction: q(0) = 31848/3479.**

### Which weights these are

The fifteen drawn rows denote unordered **boundary pairs**. Their weights are the measured response quantities `g(i,j)` defined in the page as minus the injection at `i` under the unit boundary assignment at `j`. A printed row numerator divided by 20874 is such a pair weight. The page separately refers to **18 native physical edges** and their conductances. A row does not assert a physical edge between its endpoint labels, and its pair weight is not identified with an original edge conductance. The energy equality is supplied by the page; I did not derive or independently check the boundary response from an undisclosed native graph.

## B2 — simultaneous cancellation and directions

Sources: `B-control-overview.png`, `B-control-detail.png`, `B-control-changed.png`, and the B reader page. The page fixes boundary order `(0,1,2,9,10,11)` and assignment `(x,0,1,0,0,z)`. Horizontal position denotes `x` and upward vertical position denotes `z`. It identifies positive edge-9 current with `4 → 5`, positive edge-10 current with `5 → 6`, and provides the two sign rules.

### Construction of a simultaneous zero

In the overview, the solid increasing line is labeled C9 and the dashed decreasing line C10. They intersect within the unit square, near `x = 3/4` and between `z = 1/2` and `z = 3/4`. The construction is to select that intersection, then project to the labeled axes. The axes and visible crossing support existence within the permitted range, but do not supply exact rational coordinates.

The page supplies:

`2912x − 2954z = 490`

`1224x + 1683z = 1869`.

Eliminating `z` gives

`x = (490·1683 + 2954·1869) / (2912·1683 + 2954·1224) = 38/51`.

Eliminating `x` gives

`z = (2912·1869 − 1224·490) / (2912·1683 + 2954·1224) = 29/51`.

Both fractions lie strictly between 0 and 1. Direct substitution gives the numerators

`2912·38 − 490·51 − 2954·29 = 110656 − 24990 − 85666 = 0`

and

`1224·38 − 1869·51 + 1683·29 = 46512 − 95319 + 48807 = 0`.

**Prediction: the control pair (x,z) = (38/51,29/51) makes both currents zero.**

### Directions at Q = (1/2,9/10)

The overview places the open point Q above both zero lines at its horizontal coordinate. The page says above C9 means negative edge-9 current and above C10 means positive edge-10 current.

**Prediction at Q:** edge 9 carries current **5 → 4**; edge 10 carries current **5 → 6**.

The visible vertical comparisons determine these directions; no exact current magnitudes are needed for this task.

### Directions at P = (1/2,3/4)

In the detail PNG, P is the open point at the central `x = 1/2`, `z = 3/4` grid intersection. The dashed C10 line passes below P at that same `x`. Therefore edge-10 current is positive: **5 → 6**.

The solid C9 line is absent from this detail rectangle. In the overview it lies below P's height at `x = 1/2`. Its page equation gives the exact height

`z_C9(1/2) = (2912·(1/2) − 490)/2954 = 69/211 < 3/4`.

Thus P lies above C9 and edge-9 current is negative: **5 → 4**. C9 is below the whole detail rectangle: at the detail's `x` endpoints its heights are `293/1055` and `397/1055`, both below the bottom `z = 7/10`, and the line is increasing.

**Prediction at P:** edge 9 carries current **5 → 4**; edge 10 carries current **5 → 6**.

As a check on the supplied detail rationale, C10 has height `419/561` at `x = 1/2`; P is above it by `3/4 − 419/561 = 7/2244`. The declared 570-pixel unit scale gives `665/374` pixels, less than 8. The detail scale is ten times larger and gives `3325/187` pixels, greater than 8. These are geometric calculations from the supplied equations and declared scale, not a claim about human discrimination.

### Conductance change

The change PNG distinguishes solid original C9 from short-dashed changed C9, and draws one long-dashed C10 for both laws. Their visible intersections suggest the constructed control pair persists. I do not use pixel coincidence as the exact justification.

The changed equations supplied in the page are

`10091 j9 = 4600x − 1286 − 3766z`

`10091 j10 = 2448x − 3738 + 3366z`.

At `(38/51,29/51)`, the first numerator is

`(4600·38 − 1286·51 − 3766·29)/51`

`= (174800 − 65586 − 109214)/51 = 0`.

The second numerator is exactly twice the original C10 numerator and is therefore also zero. Since the new scale 10091 is positive, both changed currents are zero.

**Prediction: the same control pair still cancels both currents after doubling edge 10's conductance.**

At P, the supplied equations give:

| Current | Original law, scale 6958 | Changed law, scale 10091 |
|---|---:|---:|
| j9 | `(2912/2 − 490 − 2954·3/4)/6958 = −51/284` | `(4600/2 − 1286 − 3766·3/4)/10091 = −3621/20182` |
| j10 | `(1224/2 − 1869 + 1683·3/4)/6958 = 3/3976` | `(2448/2 − 3738 + 3366·3/4)/10091 = 21/20182` |

**Prediction: neither original current magnitude remains valid at P.** Both directions remain the same because the signs remain negative for edge 9 and positive for edge 10. Coincidence of C10's zero line specifies its zeros, not its magnitude away from that line.

## Reading limits and unresolved issue

The supplied meanings suffice for A2 and both B offers. Their requested predictions and exact computations are recorded above. The only unresolved instruction conflict encountered is A1's page-level height comparison versus the positions in the supplied PNG. Its two conditional readings remain recorded separately. No author/native comparison has been used to select between them or revise this record.
