# Raw native brief

Start at the integer 0. A legal move adds exactly one of the integers 12, 20, or 34. Every intermediate state is an integer. Moves may be repeated, but no subtraction, fractional move, or other move is legal. For each target 62, 86, and 63, decide whether a finite legal sequence reaches it. Supply a legal sequence when one exists and an exact obstruction otherwise.

Repeat those three questions under each of these changed laws:

1. Permit addition and subtraction of whole increments 12, 20, and 34, with integer intermediate states.
2. Permit addition of a nonnegative rational multiple of any increment, with rational intermediate states permitted.

These inputs were independently selected for this audit. No drawing, residue, threshold, quotient, or anticipated answer was supplied with the brief. The auditor did not inspect the project's other examples, so this establishes an independently chosen case, not a search-certified assertion that the numbers never appeared elsewhere.

## Source and audit conditions

The only pre-existing project file read was [handoff.md](sandbox:/workspace/scratch/147d6c19b989/Q187/handoff.md). Its SHA256 was checked as `c3995a529610f1506932fd2d832edd9f318581a729eb4a7487968409a979e373`. The source was not modified. No graphical hint or expected answer was requested from its author.

The native brief falls under handoff §1, query 2. Its controls fall under unrestricted integer coefficients and nonnegative rational coefficients. A list of independent target queries is expressly supported. The construction below applies handoff §§2–6 and §8.

The fixed resource policy was one A4 page, 210 × 297 mm, a minimum pitch of 5.5 mm, and labels at least 10 pt. This policy was declared before computing any instance-specific distances. Integer/rational arithmetic, exact label comparison, ordered-position comparison, and finite path following are charged separately below. No claim of optimal drawing design is made.

## Drawing specification and reader instructions

This section precedes the answers. The drawing is [cold-audit.svg](sandbox:/workspace/scratch/147d6c19b989/Q187/cold-audit.svg).

![Derived drawing for the native brief and both changed laws](sandbox:/workspace/scratch/147d6c19b989/Q187/cold-audit.svg)

### Forward integer panel

The lower panel has lanes labelled by residues 0, 2, 4, 6, 8, and 10 modulo 12. Their horizontal coordinates, in millimetres, are respectively 44, 69, 94, 119, 144, and 169. The first attainable values in that lane order are respectively 0, 74, 40, 54, 20, and 34. Their derivation and certificate appear below.

The ordered row labels are exactly

\[
0,12,20,32,34,40,46,52,54,60,62,63,66,68,74,86,88,94,108.
\]

For the value at zero-based index \(j\) in this list, its SVG vertical coordinate is \(238-7.5j\) mm. Thus larger native integers appear higher. Adjacent displayed rows have 7.5 mm pitch; adjacent lanes have 25 mm pitch. The gaps denote order, not differences of native values.

| Mark or spatial relation | Exact native meaning |
|---|---|
| Lane labelled \(r\) | Values congruent to \(r\pmod {12}\) |
| Thin vertical guide | Alignment with that residue; it asserts no attainability |
| Row labelled \(n\) | The exact integer \(n\) |
| Higher row | Larger native integer; no metric assertion |
| Filled point labelled \(w\) | The least attainable value \(w_r\) in that residue |
| Tick on a displayed row | That displayed value equals \(w_r+12q\) for an integer \(q\ge0\) |
| Upward arrow labelled `w+12q` | The quantified discrete set \(\{w_r+12q:q\in\mathbb N\}\), including values without displayed rows |
| Ray stem between ticks | Support for the quantified notation; it adds no intermediate values |
| Open point labelled by a target | That exact target, aligned with its computed residue and its ordered height |
| An absent residue lane | No legal forward sum has that residue |

Here \(\mathbb N=\{0,1,2,\ldots\}\). The target 63 has no drawn lane; its computed residue and the complete list of absent residues are printed in the footer. Absence is not an unlabeled gap whose meaning the reader must guess.

Read a forward query as follows:

1. Compute its remainder modulo 12 using the printed native integer.
2. Locate that residue lane. If it is absent, stop: the certificate's closure condition supplies the obstruction.
3. Compare the target's height with the lane's first attainable value. Check the exact numeric labels if needed.
4. If the target is at or above that first value, compute \(q=(b-w_r)/12\), recover the predecessor word printed below, and append \(q\) additions of 12.

An arrow alone does not authorize a fractional value or a different residue.

### Signed integer control panel

The upper-left panel has two separated quotient positions, labelled 0 and 1 modulo 2, at \((36,44)\) and \((76,44)\) mm. The start is at position 0. Target names are placed beneath their computed quotient position. Coincident quotient positions mean equality of remainders, not equality of native integers.

Compute \(b\bmod2\) and compare its position with the start's. The exact certificate below proves why every whole signed increment fixes that position and why the zero position is sufficient for this changed law. Remainder arithmetic is part of the reading cost.

### Nonnegative rational control panel

The upper-right panel gives one single-step path for each target. It uses a common literal scale of 0.5 mm per native unit and a common start coordinate \(x=130\) mm. The paths for 62, 63, and 86 lie respectively at heights 34, 44, and 54 mm, with exact endpoint coordinates 161, 161.5, and 173 mm. Their labels are respectively \((31/6)12\), \((21/4)12\), and \((43/6)12\).

Check each multiplier is nonnegative and multiply it by 12. These paths use the changed law's permitted rational coefficients. They are not forward integer words.

### Physical bound

The lower panel's finite row list is the union of its thresholds, targets, and all values \(w_r+a_i\). There are 27 values before deduplication and 19 distinct values. A literal common scale respecting 5.5 mm pitch between the adjacent labels 62 and 63 would require at least \(108\cdot5.5=594\) mm of vertical extent, before headings and explanations. It fails the 297 mm height budget. The rank-spaced fallback in handoff §6 reduces this extent to \(18\cdot7.5=135\) mm. All three panels fit the declared single A4 page.

The SVG has exact page dimensions and coordinates. Its XML and geometric pitches were checked. No raster rendering or human legibility test was performed; a rendering library was unavailable. Thus the geometric and font-size budget is checked, while the practical readability claim is limited to the specified layout.

## Answers

| Target | Forward integer law | Exact witness or obstruction |
|---:|---|---|
| 62 | No | \(62\equiv2\pmod {12}\), but \(62<74=w_2\) |
| 86 | Yes | Word \((20,20,34,12)\): states \(0,20,40,74,86\) |
| 63 | No | \(63\equiv3\pmod {12}\), and residue 3 has no attainable value |

| Target | Signed integer control | Nonnegative rational control |
|---:|---|---|
| 62 | Yes: \(-12+20+20+34=62\) | Yes: \((31/6)12=62\) |
| 86 | Yes: \(12+20+20+34=86\) | Yes: \((43/6)12=86\) |
| 63 | No: every whole signed sum is even | Yes: \((21/4)12=63\) |

The signed control's short witnesses in this table are independently checked native witnesses. The handoff's prescribed diagonal-normalization witness is also given below.

## Exact derivation and normalization certificate

### 1. Write the admissible witness relation

The original question is

\[
\operatorname{Reach}_{\mathbb N}(b)
\iff
\exists n\in\mathbb N\;\exists j_1,\ldots,j_n\in\{1,2,3\}\;\exists s_0,\ldots,s_n\in\mathbb Z:
\quad s_0=0,\quad s_n=b,\quad s_t=s_{t-1}+a_{j_t},
\]

where \((a_1,a_2,a_3)=(12,20,34)\).

Counting each letter gives the exact equivalent relation

\[
\operatorname{Reach}_{\mathbb N}(b)
\iff
\exists(u,v,w)\in\mathbb N^3:\quad b=12u+20v+34w.
\]

Both directions matter. A word supplies its three nonnegative counts. Conversely, counts give the word consisting of \(u\) additions of 12, \(v\) additions of 20, and \(w\) additions of 34, with integer intermediate states. Word order can therefore be discarded for the existence query. A particular legal order is retained when a witness is requested.

### 2. Normalize using the legal increment 12

The minimum increment is \(m=12\). Appending this legal move preserves residue modulo 12 and increases the value by 12. This derives the residue coordinate from the native arithmetic.

For each \(r\in\{0,\ldots,11\}\) and \(a\in\{12,20,34\}\), construct the directed edge

\[
r\longrightarrow(r+a)\bmod12
\quad\text{with weight }a.
\]

There are 12 residue vertices and 36 formal edges. Dijkstra from residue 0 settled residues in the order \(0,8,10,4,6,2\). It performed six heap pushes, six heap pops, 18 edge relaxations, five strict improvements, and no stale pop. Equal choices, if any, are resolved by input order; no aesthetic selection is involved.

The resulting exact data are:

| Residue \(r\) | \(w_r\) | Predecessor edge | Attaining word |
|---:|---:|---|---|
| 0 | 0 | Root | Empty word |
| 2 | 74 | \(4\xrightarrow{34}2\) | \((20,20,34)\) |
| 4 | 40 | \(8\xrightarrow{20}4\) | \((20,20)\) |
| 6 | 54 | \(8\xrightarrow{34}6\) | \((20,34)\) |
| 8 | 20 | \(0\xrightarrow{20}8\) | \((20)\) |
| 10 | 34 | \(0\xrightarrow{34}10\) | \((34)\) |
| 1, 3, 5, 7, 9, 11 | \(\infty\) | None | None |

Every finite threshold has the displayed remainder and is attained by its displayed word. Every edge from a finite residue has an even destination, so none leads to an infinite residue.

### 3. Retain and check every local inequality

Each table entry has the form \((s;w_s\le w_r+a)\), where \(s=(r+a)\bmod12\). This prints all 18 inequalities required by handoff §6; none is inferred from visual sampling.

| Source \(r\) | Add 12 | Add 20 | Add 34 |
|---:|---|---|---|
| 0 | \((0;0\le12)\) | \((8;20\le20)\) | \((10;34\le34)\) |
| 2 | \((2;74\le86)\) | \((10;34\le94)\) | \((0;0\le108)\) |
| 4 | \((4;40\le52)\) | \((0;0\le60)\) | \((2;74\le74)\) |
| 6 | \((6;54\le66)\) | \((2;74\le74)\) | \((4;40\le88)\) |
| 8 | \((8;20\le32)\) | \((4;40\le40)\) | \((6;54\le54)\) |
| 10 | \((10;34\le46)\) | \((6;54\le54)\) | \((8;20\le68)\) |

**Necessity.** Induct on the number of original legal moves. At zero moves the attained value and its threshold are both 0. If an attained value \(t\) has residue \(r\) and \(w_r\le t\), then after adding \(a\), the certificate gives

\[
w_{(r+a)\bmod12}\le w_r+a\le t+a.
\]

The finite-residue closure check also prevents reaching an absent lane. Therefore no finite legal word reaches a value below its residue threshold or reaches an absent residue.

**Sufficiency.** If \(r=b\bmod12\), \(w_r<\infty\), and \(b\ge w_r\), then \(q=(b-w_r)/12\) is a nonnegative integer. Take the predecessor word attaining \(w_r\) and append \(q\) copies of the original legal move 12. It attains \(b\).

Together these prove, for every integer target, including negative targets,

\[
\operatorname{Reach}_{\mathbb N}(b)
\iff
w_{b\bmod12}<\infty\ \land\ b\ge w_{b\bmod12}.
\]

This is the normalization certificate for the graphical meaning: lane identity denotes congruence; relative height denotes the independent order test.

### 4. Check the recovered native witness

For 86, its predecessor word is \((20,20,34)\), and \((86-74)/12=1\). Appending one 12 gives \((20,20,34,12)\). Each letter is an original allowed increment, all five states are integers, and the last is 86.

For 62, the induction proves its lower position in lane 2 is an obstruction to every finite word. For 63, every original move is even, giving the independent direct verification that it cannot reach an odd target.

## Changed-law certificates

### Signed integer law

Collecting signed coefficients gives \(b=12u+20v+34w\) for \((u,v,w)\in\mathbb Z^3\). Every such value is even. Conversely, \(2=3\cdot12-34\), so every even integer is a legal signed sum. Thus the exact subgroup is \(2\mathbb Z\).

For an explicit certificate matching handoff §4, take

\[
A=\begin{bmatrix}12&20&34\end{bmatrix},\quad
U=\begin{bmatrix}1\end{bmatrix},\quad
V=\begin{bmatrix}3&-5&-4\\0&3&-1\\-1&0&2\end{bmatrix}.
\]

Direct multiplication gives \(UAV=[2\;0\;0]\), \(\det U=1\), and \(\det V=1\). The derived residual condition is \(b\equiv0\pmod2\). For even \(b\), the prescribed choice \(z=(b/2,0,0)^T\) recovers

\[
Vz=(3b/2,0,-b/2)^T.
\]

It gives \(62=93\cdot12-31\cdot34\) and \(86=129\cdot12-43\cdot34\). The shorter signed words in the answer table also check directly. The upper-left quotient panel is therefore sufficient under this changed law.

### Nonnegative rational law

The witness relation is \(b=12u+20v+34w\) with \((u,v,w)\in\mathbb Q_{\ge0}^3\). All such values are nonnegative. Conversely, for every nonnegative rational \(b\), the source-first independent column subset \(\{12\}\) gives \((u,v,w)=(b/12,0,0)\). This is exactly the positive branch of handoff §5; the rank is one, and the first tested singleton suffices for all three targets.

Thus the nonnegative rational ray is exact for this changed law. The three upper-right paths depict the recovered one-step witnesses, with their fraction multiplications explicitly charged.

## What a prior portrayal loses, and what it does not

Two initially plausible readings are the integer quotient modulo \(\gcd(12,20,34)=2\), and membership in the nonnegative rational cone. The first records parity; the second records nonnegativity. Even their conjunction accepts both 62 and 86, while the original forward integer law distinguishes them. The threshold construction repairs the missing lower bound within a residue class.

This is a failure of those **reading rules**. It is not a claim that fully labelled pictures of 62 and 86 are identical: their exact target labels differ. If the reader is permitted to reconstruct and solve the original Diophantine equation from those labels, the entire labelled portrayal still supplies the original data. Likewise, an existing exact forward reachability diagram through 86 can decide all three bounded queries and should be retained under handoff §3.6. No information-theoretic superiority over such a depiction has been shown.

The changed laws isolate the loss. The parity quotient becomes a sufficient test for unrestricted signed integer coefficients. The nonnegative ray becomes sufficient when nonnegative rational coefficients are legal. Neither implication transfers back to forward whole increments.

## Work, representation, and reading costs

The counts below distinguish discovery, certification, drawing, and reading. They are operation and representation counts for this case, not timing measurements or a universal complexity comparison.

| Activity | Charged work |
|---|---|
| Native normalization | One word-to-count equivalence in both directions; minimum of three increments; 12 residues and 36 formal weighted edges |
| Shortest-path computation | 18 relaxed edges; 6 pushes and 6 pops; 5 successful updates; 0 stale pops |
| Arithmetic within those relaxations | 18 residue additions, 18 remainders, 18 candidate-distance additions, 18 improvement/undiscovered tests; 6 popped-distance equality checks; heap maintenance is charged separately by its 12 heap operations |
| Bridge and global certificate | Five non-root predecessor equalities, 18 outgoing-edge inequalities, 18 destination residue checks, and finite-residue closure; the inductive and constructive arguments above |
| Signed-control normalization | One 1-by-3 integer diagonalization; 9 scalar products and 6 additions check the displayed matrix product; 9 scalar products and 5 additions/subtractions check its determinant |
| Rational-control normalization | Three one-variable solves using the first nonzero column, and three coefficient-sign checks |
| Height compression | Sort/deduplicate 27 supplied values into 19 ordered labels; store the value-to-row map |
| Main forward panel | 62 graphical primitives: 19 row guides, 6 lane guides, 6 ray stems, 6 arrowheads, 17 legal ticks, 6 threshold points, 2 target points |
| Control panels | 14 additional primitives: 2 quotient ports, 3 rational path segments, 3 arrowheads, 3 start points, 3 endpoint points |
| Visible labels | 61 text labels, 455 UTF-8 bytes = 3640 bits; this counts the literal visible strings, not SVG markup, font data, or an asserted minimum encoding |
| Physical representation | One 210 × 297 mm page; 10 pt minimum label size; 7.5 mm row pitch and 25 mm lane pitch in the lower panel |
| Reading the three forward decisions | Three remainder divisions, two height/order comparisons, one absent-residue lookup |
| Recovering and checking the positive forward witness | One subtraction, one exact division, three predecessor transitions, one appended move, and four native additions |
| Reading the signed control | Three parity computations and three comparisons with the zero quotient position; witness expansion is an additional cost if desired |
| Reading the rational control | Three nonnegativity checks and three exact rational multiplications by 12 |

All lower-panel numeric labels are integers between 0 and 108, requiring at most seven binary digits per value. Repetition counts are printed rather than expanded silently. The diagram does not encode the infinite legal set as an uncharged continuous segment: its arrow invokes the explicit quantified rule proved above.

**Ordinary symbolic work.** The same threshold table answers the queries with the same remainder and order tests without a drawing. For just these three targets, an even shorter symbolic proof exists. For 62, divide its proposed sum by two to obtain \(6u+10v+17w=31\). Parity and \(17w\le31\) force \(w=1\). Then \(3u+5v=7\), so \(v\le1\), while reduction modulo 3 requires \(v\equiv2\pmod3\), a contradiction. The word for 86 and parity obstruction for 63 then finish the brief. The full threshold computation is therefore additional work for these isolated questions; its output also answers every future integer target for these increments.

**The same convention authored by a human.** A human author supplied with the same native brief and the same written algorithm can construct the same thresholds, quotient, paths, labels, and certificate. Conditional on identical computations and layout, the mathematical information and the stated reading costs are identical. This audit measured neither authoring time nor reader accuracy or effort. It supports no measured human advantage.

## Sufficiency, omissions, and mathematical-error check

The following written steps were sufficient without an author's hint:

- Handoff §3.1 determined the exact witness relation and the word information that could be discarded.
- Handoff §6 derived the modulus from a legal move, the residue transition relation from legal additions, the thresholds from shortest paths, and the witness/obstruction test in both directions.
- Handoff §6's local inequalities and predecessor paths supplied a finite certificate for the unbounded statement.
- Handoff §§2 and 6 supplied the fallback from literal heights to ordered labelled rows.
- Handoff §§4–6 distinguished the changed arithmetic laws and supplied their appropriate residual relations.
- Handoff §§3.4–3.6 and 8 supplied the dictionary, reader procedure, original-law check, prior-portrayal qualification, and cost comparison.

No extra mathematical premise was needed for this instance. Choosing the inputs, resolving drawing coordinates, retaining predecessors, and implementing shortest paths remained actual work; the handoff supplies an algorithm rather than a precomputed answer. The precise instruction to fix resources “before seeing the case” is only partially evidenced by this transcript: the budget was stated before the first instance calculation, not independently preregistered before the auditor considered candidate numbers. This is a procedural limitation of the audit, not a mathematical correction to the handoff.

**Mathematical error found:** none in the forward integer construction or either changed-law construction exercised here. No handoff statement was silently changed to make this result work. The audit does not certify the unexercised general vector or semialgebraic-covering branches. In particular, passing this case cannot verify the full final guarantee over every advertised native class.

**Actual scope:** one cold application by an AI agent, with exact symbolic reasoning and a standard-library numerical check, to one independently selected list of three forward-integer queries and two explicit law changes. It is not a human transfer study, a blinded usability study, or evidence that the procedure discovers arbitrary graphical interpretations outside its published mathematical library.

## Runnable independent check

The following complete Python 3 program re-derives the distances, checks every certificate inequality, checks the changed-law matrix, and compares the derived rule against independent forward dynamic programming through 108. The bounded comparison is only a computational cross-check; the induction above proves the unrestricted statement.

```python
from fractions import Fraction
from heapq import heappop, heappush

increments = (12, 20, 34)
targets = (62, 86, 63)
m = min(increments)
distance = [None] * m
predecessor = [None] * m
distance[0] = 0
queue = [(0, 0)]
counts = dict(pushes=1, pops=0, relaxations=0, improvements=0, stale=0)
settled = []

while queue:
    value, residue = heappop(queue)
    counts["pops"] += 1
    if value != distance[residue]:
        counts["stale"] += 1
        continue
    settled.append(residue)
    for increment in increments:
        destination = (residue + increment) % m
        candidate = value + increment
        counts["relaxations"] += 1
        old = distance[destination]
        if old is None or candidate < old:
            distance[destination] = candidate
            predecessor[destination] = (residue, increment)
            heappush(queue, (candidate, destination))
            counts["pushes"] += 1
            counts["improvements"] += 1

expected = [0, None, 74, None, 40, None, 54, None, 20, None, 34, None]
assert distance == expected
assert settled == [0, 8, 10, 4, 6, 2]
assert counts == dict(pushes=6, pops=6, relaxations=18, improvements=5, stale=0)

def predecessor_word(residue):
    reverse_word = []
    while residue != 0:
        prior, increment = predecessor[residue]
        reverse_word.append(increment)
        residue = prior
    return tuple(reversed(reverse_word))

for residue, value in enumerate(distance):
    if value is None:
        continue
    word = predecessor_word(residue)
    assert sum(word) == value
    assert value % m == residue
    assert all(increment in increments for increment in word)
    for increment in increments:
        destination = (residue + increment) % m
        assert distance[destination] is not None
        assert distance[destination] <= value + increment

rows = sorted(
    {value for value in distance if value is not None}
    | set(targets)
    | {
        value + increment
        for value in distance if value is not None
        for increment in increments
    }
)
assert rows == [0, 12, 20, 32, 34, 40, 46, 52, 54, 60,
                62, 63, 66, 68, 74, 86, 88, 94, 108]

def derived_reachable(target):
    threshold = distance[target % m]
    return threshold is not None and target >= threshold

brute = [False] * (max(rows) + 1)
brute[0] = True
for value in range(1, len(brute)):
    brute[value] = any(
        value >= increment and brute[value - increment]
        for increment in increments
    )
assert all(brute[value] == derived_reachable(value)
           for value in range(len(brute)))
assert [derived_reachable(target) for target in targets] == [False, True, False]
assert all(not derived_reachable(value) for value in range(-24, 0))

word = predecessor_word(86 % m) + (m,) * ((86 - distance[86 % m]) // m)
assert word == (20, 20, 34, 12)
assert sum(word) == 86

V = ((3, -5, -4), (0, 3, -1), (-1, 0, 2))
product = tuple(sum(increments[i] * V[i][j] for i in range(3))
                for j in range(3))
determinant = (
    V[0][0] * (V[1][1] * V[2][2] - V[1][2] * V[2][1])
    - V[0][1] * (V[1][0] * V[2][2] - V[1][2] * V[2][0])
    + V[0][2] * (V[1][0] * V[2][1] - V[1][1] * V[2][0])
)
assert product == (2, 0, 0)
assert determinant == 1
assert all(increment % 2 == 0 for increment in increments)
assert 3 * 12 - 34 == 2
for target, coefficients in {62: (-1, 2, 1), 86: (1, 2, 1)}.items():
    assert sum(a * c for a, c in zip(increments, coefficients)) == target
    z = target // 2
    assert 12 * (3 * z) + 34 * (-z) == target
assert 63 % 2 == 1

rational_witnesses = {62: Fraction(31, 6),
                      86: Fraction(43, 6),
                      63: Fraction(21, 4)}
assert all(q >= 0 and 12 * q == target
           for target, q in rational_witnesses.items())
assert (max(rows) - min(rows)) * Fraction(11, 2) > 297
assert (len(rows) - 1) * Fraction(15, 2) == 135

print("Verified thresholds:", distance)
print("Forward decisions:", dict(zip(targets, map(derived_reachable, targets))))
print("Recovered word:", word)
print("Dijkstra counts:", counts)
print("All local inequalities, control certificates, and finite cross-checks passed.")
```
