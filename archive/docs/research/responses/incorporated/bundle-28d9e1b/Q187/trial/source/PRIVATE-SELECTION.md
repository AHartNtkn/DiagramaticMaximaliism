# Sealed source-author selection notes and exact answers

PRIVATE: the applying designer must not read this file or PRIVATE-GENERATE.py
before completing the independent application. Only native.json and BRIEF.md
are public source inputs.

## Selection status and provenance

This is the first selected native source. It is retained without replacement.
The source is newly constructed for this trial; it is not taken from an
external empirical controller or a cited publication. The construction is
deliberate. It was not randomly sampled and the source author was not blind
to its mathematics. No designer method, examples, output, or intended
intermediate concept was supplied to the source author. The only input file
read by the source author was SOURCE-CONTRACT.md.

The native mathematical system is the complete commissioning table of the
controller, with commands and release readings as stated in the public brief.
No physical validation of an actual specimen-routing apparatus is claimed.
The private generative description below is a way of producing this exact
finite controller specification, not extra information required to execute it.

The case was selected to separate exact firmware identity, immediate output
agreement, and agreement after arbitrary future commands. The word comparison
was fixed to test whether equality of the present release decision is enough
to justify reusing a controller after a commissioning recipe. The single-output
patch was fixed to test whether an explanation valid for the original output
law survives a native change. No diagram was supplied.

The physical allowances in the source contract were not selected or changed
to fit this case.

## Private finite generator and anticipated explanation

Take all 24 permutations of four distinct letters A, B, C, D. Number them in
lexicographic order starting at zero. Firmware name M(i+1), for i from 0 to 23,
denotes permutation number (7i + 5) modulo 24. This is a bijective relabeling.

On a tuple (a,b,c,d), the commands act by:

* index sends it to (d,a,b,c);
* exchange sends it to (b,a,c,d);
* reverse sends it to (d,c,b,a).

The release reading is 1 exactly when the first letter is A or B.
Commands move letters but do not inspect their identities.

The anticipated explanation forgets the distinction A versus B and C versus D,
while retaining the two positions occupied by A or B. There are six possible
two-position sets. The four exact permutations for each such set yield the
same release reading after every command sequence. Distinct sets can be
distinguished using suitable commands. Thus the original controller has six
future-reading equivalence classes of four exact modes apiece. These facts
were withheld from the public brief.

The generator's mapping is:

| Firmware mode | Private tuple | Original release |
| --- | --- | --- |
| M01 | ADCB | 1 |
| M02 | CABD | 0 |
| M03 | DACB | 0 |
| M04 | ACBD | 1 |
| M05 | BCDA | 1 |
| M06 | CDAB | 0 |
| M07 | DCBA | 0 |
| M08 | BACD | 1 |
| M09 | CADB | 0 |
| M10 | DBAC | 0 |
| M11 | ACDB | 1 |
| M12 | BDAC | 1 |
| M13 | CDBA | 0 |
| M14 | ABCD | 1 |
| M15 | BADC | 1 |
| M16 | CBAD | 0 |
| M17 | DBCA | 0 |
| M18 | ADBC | 1 |
| M19 | BDCA | 1 |
| M20 | DABC | 0 |
| M21 | ABDC | 1 |
| M22 | BCAD | 1 |
| M23 | CBDA | 0 |
| M24 | DCAB | 0 |

The original classes, computed by exhaustive paired search, are:

| Original future-reading class | Exact firmware modes |
| --- | --- |
| 1 | M01, M05, M11, M19 |
| 2 | M02, M10, M16, M20 |
| 3 | M03, M09, M17, M23 |
| 4 | M04, M12, M18, M22 |
| 5 | M06, M07, M13, M24 |
| 6 | M08, M14, M15, M21 |

## Answers to the fixed questions

### Question 1

Final exact mode: M02. Complete release trace:
[0, 1, 0, 0, 1, 1, 0].

| Step | Command just completed | Mode | Release |
| --- | --- | --- | --- |
| 0 | initial | M17 | 0 |
| 1 | index | M18 | 1 |
| 2 | exchange | M20 | 0 |
| 3 | index | M06 | 0 |
| 4 | reverse | M15 | 1 |
| 5 | exchange | M21 | 1 |
| 6 | index | M02 | 0 |

### Question 2

M01 and M05 agree after every finite command sequence. Their private tuples
are ADCB and BCDA; the
positions whose letters belong to {A,B} coincide. Every command applies
the same position permutation to either tuple, so that equality is preserved
by one command. Induction on the sequence length proves equality of the
release readings after every finite sequence. The empty sequence is included.
Exhaustive paired search also found no distinguishing sequence.

### Question 3

Shortest distinguishing sequence: `index` (length 1). Its final modes are M15 and M03, with readings 1 and 0.
The initial readings agree, so a sequence of length zero cannot distinguish
them. The displayed one-command witness is therefore shortest.

### Question 4

For every start, the immediate readings after P and Q agree. On private tuple
(a,b,c,d), P yields (d,c,a,b), while Q yields (d,a,b,c); both therefore read
the original letter d. Their exact final firmware modes differ for all
24 starts. Complete enumerated checks are:

| Start | P final mode | P reading | Q final mode | Q reading |
| --- | --- | --- | --- | --- |
| M01 | M22 | 1 | M15 | 1 |
| M02 | M17 | 0 | M24 | 0 |
| M03 | M05 | 1 | M12 | 1 |
| M04 | M10 | 0 | M03 | 0 |
| M05 | M18 | 1 | M14 | 1 |
| M06 | M08 | 1 | M05 | 1 |
| M07 | M21 | 1 | M01 | 1 |
| M08 | M07 | 0 | M10 | 0 |
| M09 | M19 | 1 | M22 | 1 |
| M10 | M09 | 0 | M13 | 0 |
| M11 | M12 | 1 | M08 | 1 |
| M12 | M02 | 0 | M23 | 0 |
| M13 | M14 | 1 | M11 | 1 |
| M14 | M24 | 0 | M20 | 0 |
| M15 | M13 | 0 | M16 | 0 |
| M16 | M03 | 0 | M07 | 0 |
| M17 | M11 | 1 | M18 | 1 |
| M18 | M16 | 0 | M09 | 0 |
| M19 | M04 | 1 | M21 | 1 |
| M20 | M23 | 0 | M06 | 0 |
| M21 | M06 | 0 | M02 | 0 |
| M22 | M20 | 0 | M17 | 0 |
| M23 | M01 | 1 | M04 | 1 |
| M24 | M15 | 1 | M19 | 1 |

They cannot be substituted for arbitrary continued use. Starting at M01,
P ends at M22 and Q ends at M15. Shortest distinguishing sequence: `exchange` (length 1). Its final modes are M16 and M21, with readings 0 and 1.
Their immediate readings agree, so the additional sequence is shortest.

## Answers under the native service patch

The patch changes only release(M02) from 0 to 1.

For M01 and M05: Shortest distinguishing sequence: `index exchange index` (length 3). Its final modes are M02 and M10, with readings 1 and 0.

For M01 and M04: Shortest distinguishing sequence: `index` (length 1). Its final modes are M15 and M03, with readings 1 and 0.

No pair of distinct starting modes continues to agree after every finite
command sequence. Exact paired searches distinguish every such pair;
all 24 resulting classes are singletons.

An independent mathematical check uses the regular action of S4 on all
24 arrangements. The commands index and exchange generate S4. Under the
patch, exactly 13 states have reading 1. If two distinct starts had identical
future readings, the accepting-state set would have a nonidentity translation
symmetry in the corresponding regular action. It would then be a union of
orbits of a nontrivial subgroup; the subgroup order would divide both 24 and
13. Their greatest common divisor is 1, which rules that out. The executable
finite check does not rely on this argument.

## Reproduction and verification

Run `python3 PRIVATE-GENERATE.py` from any working directory. It regenerates
the exact public tables, the fixed public brief, and this private report.
The program asserts totality and closure of every action, the exact trace
for Question 1, the state and recipe answers, the six original classes,
and the 24 patched classes. For each state pair, breadth-first search visits
at most 576 ordered state pairs; a returned sequence is shortest, and
exhaustion without a disagreement proves agreement for all finite sequences.
Every original class was also checked against the independent binary-position
criterion for all 576 ordered pairs.

Frozen public native.json SHA-256: `94995321c31a535acc37a4f246617e323b808cf0c2d93b0852a363a76140b5ac`.

Frozen public BRIEF.md SHA-256: `3998f3d4bea7c0daea1c074633f41e2f5f4e67bcdb6c71fc1ae4259d23755f53`.
