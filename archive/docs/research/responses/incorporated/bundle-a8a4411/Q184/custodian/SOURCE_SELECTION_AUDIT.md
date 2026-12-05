# Retrospective source-selection audit

## Scope and evidence status

This audit was written after the release recorded in [rationale-release.json](../evidence/rationale-release.json), which follows both completed investigation seals. It compares the original source records with [Designer A's RESULT.md](../designer-a/RESULT.md) and [Designer B's REPORT.md](../designer-b/REPORT.md). No source generator was rerun, no native query was made, and no additional mathematical investigation was commissioned for this audit. The original private notes, chronology, generator, tables, and commitments are preserved. The companion [SOURCE_SELECTION_AUDIT_EVIDENCE.json](SOURCE_SELECTION_AUDIT_EVIDENCE.json) records the inspected file versions and preservation checks.

Three evidence categories must remain distinct:

1. **Contemporaneous records:** the committed construction, enumeration, costs, source-choice note, and timestamped events written before the investigations.
2. **Retrospective decision summary:** the custodian's present account of alternatives and selection considerations not fully recorded at the time. This is not a pretrial commitment or an independently verified inventory of prior thoughts.
3. **Present mathematical comparison:** relationships between the released construction and the recorded findings. A property following from the construction does not establish that the custodian previously predicted it, or that the custodian had never anticipated it.

The evidence supports a limited claim: the two first instantiated source tables were retained, no earlier source table was generated or evaluated, and no investigative target or visual correspondence was recorded in the original selection artifacts. It does **not** support a claim that every later mathematical result was unanticipated by the source constructor. [Original notes](private/selection_notes.md); [original chronology](private/selection_chronology.jsonl).

## What was selected and how it was defined

| Source | Exact committed subject | Native operations | Native enumeration |
|---|---|---|---|
| A | The twelve even permutations of `(0,1,2,3)` | `compose(p,q)[i] = p[q[i]]`; permutation inverse | Lexicographic permutation order, named `a00` through `a11` |
| B | The sixteen linear subspaces of the three-dimensional vector space over the field with two elements | Intersection; linear span of union | Ascending eight-bit membership masks, named `b00` through `b15` |

For B, the vectors are integers `0` through `7`; vector addition is bitwise XOR. A membership mask has bit `v` set exactly when vector `v` belongs to the subspace. The generator enumerates masks that include zero, retaining exactly the XOR-closed subsets. These are the exact finite subjects committed, not later interpretations chosen to match the reports. [Generator](private/generate_sources.py); [construction mapping](private/construction_metadata.json).

The original rationale says that the choices provide “two finite exact algebras of different kinds.” It also says that no frozen method, requested target, designer work, or previous Q184 work was inspected. The source constructor was nevertheless told to choose mathematical structure, provide finite nominal elements and operations, retain the first sources, and withhold construction details. Selection was therefore constrained by the experimental task even though its discovery method and intended findings were unavailable. [Original notes](private/selection_notes.md); [original chronology](private/selection_chronology.jsonl).

The public schema declared the group laws for A, including `a00` as identity, and the lattice laws for B. Thus the source preparation supplied recognizable mathematical theories before any literal cell was inspected. A and B were not sampled uniformly from all finite operation tables, and no random sampling procedure was recorded. The deterministic generator has no seed, source-scoring function, target test, or source-rejection loop. [Schema](../sources/schema.json); [generator](private/generate_sources.py).

## Alternatives, rejections, and the limits of the record

### Documented source candidates

The pretrial record names only the retained pair. It records zero earlier source candidates generated, zero earlier candidate tables evaluated, one generation of the selected pair, and zero source rejections after table generation. No pre-generation alternative is documented in the original private note or chronology. These statements are preserved without reinterpretation. [Original chronology](private/selection_chronology.jsonl); [generation costs](private/generation_costs.json).

### Retrospective decision summary, not a contemporaneous candidate log

During preparation, alternative classes were considered informally before the committed pair was chosen. The present high-level recollection includes an order-nine affine/Steiner quasigroup, an unspecified order-twelve transformation or matrix semigroup, an unspecified cyclic/wreath-product group idea, an order-twelve dihedral group, an order-twelve dicyclic group, the divisor lattice of 36, and a fifteen-element Steiner quasigroup associated with the nonzero vectors of a four-dimensional binary vector space. Some were family-level suggestions rather than fully specified sources.

None of these alternatives was instantiated as a table, scored, queried, rendered, or rejected on the basis of an observed investigative outcome. The retrospective selection consideration was to use small familiar constructions whose native tables could be generated exactly with the standard library, and to give the two sources different algebraic definitions. No timestamped per-alternative rejection criterion exists. This paragraph is not a claim that an independently verifiable, exhaustive record of every informal alternative survives. In particular, “zero earlier candidates generated/evaluated” must not be expanded to “no other mathematical possibility was considered.”

### Construction candidates are a different count

The generator did reject candidates for **membership in the chosen mathematical subjects**. Those are not rejected experimental sources:

| Construction step | Candidates examined | Retained | Rejected | Recorded work |
|---|---:|---:|---:|---|
| Permutations of four coordinates | 24 | 12 even permutations | 12 odd permutations | 144 inversion-pair comparisons |
| Vector subsets that include zero | 128 | 16 XOR-closed subsets | 112 subsets failing XOR closure | 1,144 closure-pair checks, with early exits |

The retained cardinalities are in the commitment and construction mapping; the candidate and evaluation counts are in the original cost record. The rejection counts are the indicated subtractions. These filters implement the definitions selected in advance. They do not measure discovery success. [Generation costs](private/generation_costs.json); [commitments](../sources/commitments.json); [generator](private/generate_sources.py).

## Complete generation and interface accounting

Every generated native cell belongs to exactly one of the following four sets. The original table files preserve all literal values; this audit does not regenerate them.

| Operation | Complete generated domain | Cells written |
|---|---|---:|
| A `compose` | Every ordered pair `(a_i,a_j)`, with `0 ≤ i,j < 12` | 144 |
| A `inverse` | Every `a_i`, with `0 ≤ i < 12` | 12 |
| B `meet` | Every ordered pair `(b_i,b_j)`, with `0 ≤ i,j < 16` | 256 |
| B `join` | Every ordered pair `(b_i,b_j)`, with `0 ≤ i,j < 16` | 256 |
| **Total** | **One complete definition of each source** | **668** |

Here the numeric suffixes are padded to two digits in actual native identifiers. The join construction additionally records 3,615 XOR evaluations. Generation ran once, from `2026-12-05T16:21:08.889114+00:00` to `2026-12-05T16:21:08.891635+00:00`; recorded wall time is `0.0025128670004050946` seconds and CPU time is `0.002512102000000002` seconds. Those measurements cover generation and file materialization in that invocation. They do not measure source selection, program writing, mathematical familiarity, or total experimental effort. [Generation costs](private/generation_costs.json); [A table](private/A.table.json); [B table](private/B.table.json).

The source custodian's interface audit made two successful literal-cell requests: `compose(a00,a01)` and `meet(b00,b00)`. It also made 129 invalid requests below the budget boundary and one over-budget attempt, for 132 submitted requests in total. The 130 error responses supplied no additional native cells. These were separate custodian roles, not designer acquisition. No native-law sweep or derived-property validation was run by the custodian. The query program records each request, including errors, and its per-request evaluation time. [Interface audit](private/interface_audit.json); [query implementation](../sources/query.py).

The reports separately record 74 requests for A, of which 73 are distinct native cells, and 59 requests for B, of which 58 are distinct. This audit cites those reported acquisition totals; it does not rerun their investigations or repeat the independent audit of their ledgers. Complete source generation remains a separate 668-cell cost. [A report, Accounting](../designer-a/RESULT.md); [B report, Reproduction and accounting](../designer-b/REPORT.md).

## What the pretrial record does and does not say about anticipation

The original selection note explicitly records the two source definitions, the intention to supply different exact algebraic subjects, absence of an assigned investigative target, and absence of a recorded or selected anticipated diagram or visual correspondence. The chronology repeats that no target property, statistic, observation, explanation, or question was supplied or selected. Neither document names four coset rows, a faithful four-state action, quotient failure, a fixed-anchor paired function, a five-label sublattice, or a distributivity witness. [Original notes](private/selection_notes.md); [original chronology](private/selection_chronology.jsonl).

Those documents are not an inventory of mathematical prior knowledge. Their silence cannot establish that the custodian had never considered any such theorem. Equally, the fact that a later theorem follows from a familiar source does not establish that the custodian predicted that theorem before the trials. No pretrial prediction of the designers' exact conclusions, paths, test cells, or failed guesses is available in the source-selection record.

The retrospective decision summary is that the selected definitions were intentionally structured and tractable. A was explicitly defined using four-coordinate permutations; B was explicitly defined using subspaces and their intersection/span operations. These facts were known in the act of constructing the sources. The record does not resolve a stronger mental-state question about whether each later theorem was consciously anticipated. Claims of either complete surprise or prior theorem-specific prediction would exceed the surviving evidence.

## Comparison with Designer A

Designer A reports four three-element classes arising from left multiplication by `a01`, failure of inverse and composition to descend to those classes, and a faithful right action of the twelve native elements on the four classes. The report also documents a weak initial guess, rejected complete continuations, a later action-based product calculation, and a changed-reader-resource control. Those particular inquiries and working moves are not specified in the source-selection artifacts. [A report](../designer-a/RESULT.md).

The recovered four-state permutation arithmetic is nevertheless closely related to the original source definition. The native elements were already twelve distinct permutations of four coordinates. Consequently, existence of a faithful realization on four coordinates was intrinsic to the chosen subject before the trial. This is a statement about the construction, not evidence that the custodian preselected the designer's coset construction as its target. [Construction mapping](private/construction_metadata.json).

The relationship can be stated exactly after release. Let `p_x` be the stored permutation for native label `x`. The three labels `a00,a01,a02` are precisely the even permutations fixing coordinate zero. If this subgroup is H, the designer's row Hx is identified by `p_x⁻¹(0)`. For right multiplication by y,

`p_(xy)⁻¹(0) = p_y⁻¹(p_x⁻¹(0))`.

Thus the action on row indices is `p_y⁻¹`. The designer's chosen representative labels `a00,a03,a04,a05` identify its four rows with coordinates `0,1,2,3` in that order. Its action cards recover the inverse permutations of the source's defining functions, with the reversed composition order explicitly proved in the report. This comparison follows from the released mapping and the reported action definition; no new native evaluation is needed. [Construction mapping](private/construction_metadata.json); [A report, Complete proof](../designer-a/RESULT.md).

Natural enumeration also mattered. Lexicographic order makes `a00` the identity, `a01` a three-cycle fixing zero, and `a02` its inverse. The initial identifier-based allocation therefore encountered the identity row and part of this short cycle. The enumeration was fixed before the designer's allocation was read, but it was not a neutral random relabeling. The initial evidence and the later question depended on this conjunction of native order and the designer's acquisition rule. [Generator](private/generate_sources.py); [A report, Actual formation of the question](../designer-a/RESULT.md).

The source audit therefore supports an evidence-limited reconstruction result: the designer recovered a faithful action from inspected cells and public laws while the defining permutations were withheld. It does not turn that recovery into discovery of a property absent from, or independent of, the source's original mathematical construction.

## Comparison with Designer B

Designer B reports that `s(y) = (meet(b01,y), join(b01,y))` has repeated values, that equality of these ordered pairs fails to support representative-independent meet and join, and that five native labels form a sublattice witnessing a distributivity failure. The report explicitly distinguishes its first least-element completion from the later paired-value inquiry, records the failed prediction, and states when distributivity was recognized. Those particular inquiry choices were not specified in the original source artifacts. [B report](../designer-b/REPORT.md).

The released construction explains why this subject supplies those relationships. Its first five native labels have these meanings:

| Label | Vector set |
|---|---|
| `b00` | `{0}` |
| `b01` | `{0,1}` |
| `b02` | `{0,2}` |
| `b03` | `{0,3}` |
| `b04` | `{0,1,2,3}` |

These are the membership masks `1,3,5,9,15` in the released mapping. Since `1 XOR 2 = 3`, the three distinct one-dimensional subspaces have pairwise intersection `{0}` and pairwise span `{0,1,2,3}`. The five-label pattern used in the report was therefore already fixed by the subspace definition. In particular, b02 and b03 have the same intersection and span with b01. Their mutual meet and join resolve the representative-substitution question in the direction reported by the designer. [Construction mapping](private/construction_metadata.json); [generator](private/generate_sources.py); [B report, Exact proof and scope](../designer-b/REPORT.md).

This is a retrospective structural comparison, not a claim that the custodian consciously predicted the precise ordered-pair inquiry, its ten values, or its tested failure before the trial. No such prediction is recorded. The nondistributive five-label relation was inherent in the selected subspace lattice; the task, function s, paired layout, live alternatives, test contexts, and control were later designer choices. [Original notes](private/selection_notes.md); [B report](../designer-b/REPORT.md).

Again, the native enumeration was consequential. Ascending masks put the zero subspace first, a one-dimensional subspace second, and two more one-dimensional subspaces followed by their plane immediately afterward. A first-row acquisition naturally encountered the zero-subspace identities. The designer's later choice of the next nominal anchor made the displayed duplicate pair arise among the next early labels. These consequences can now be identified without asserting that the custodian knew the designer's acquisition rule. The labels were not shuffled or chosen by an outcome-screening procedure. [Generator](private/generate_sources.py); [B report, Initial figure and material revision](../designer-b/REPORT.md).

## Chronology and conclusion

| Recorded UTC time | Recorded event |
|---|---|
| `16:18:53.801655`, 2026-12-05 | Source choice and scope recorded; the two retained definitions named |
| `16:21:08.889114`–`16:21:08.891635` | One generation of the exact definitions |
| `16:21:09.110575` | Public commitments written |
| `16:22:17.450809` | Interface audit completed; two valid native-cell checks recorded |
| `17:00:20.813565` | Root authorized retrospective access after completed investigation seals |

The first two recorded events in the original chronology have the same timestamp; the record does not supply a separate earlier timestamp for every preparatory decision. [Original chronology](private/selection_chronology.jsonl); [generation costs](private/generation_costs.json); [release](../evidence/rationale-release.json).

The selection avoided post-generation source replacement and outcome-based screening. It did not remove mathematical judgment from source preparation. Both subjects were selected from familiar structured mathematics, both exposed recognizable laws, and their natural enumerations favored specific early records. A's final action recovers arithmetic already present in the defining four-coordinate permutations; B's local counterexample follows from the selected subspace geometry. The recorded experiments can demonstrate inquiry and reconstruction under withheld definitions. These two hand-selected cases, and this source audit, do not establish that the subsequent findings were mathematically unanticipated by every participant or that the method performs similarly on an independently sampled population of finite subjects.
