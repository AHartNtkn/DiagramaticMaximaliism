# Independent comparison B: complete result

## Result and scope

The 36 supplied cells and public B laws force the entire unlabeled ten-element operation: it is the algebra of the empty partial map and the nine singleton partial bijections on a three-state set. The initial information permits exactly **48 distinct labeled operation tables**. Four additional literal cells select exactly one of those tables, so **40 cells were acquired and 60 cells were deduced**. No complete native table was consulted.

The selected inquiry was independent: classify what the supplied information forces, distinguish unresolved labels from unresolved proof, recover the exact product rule, and determine the minimum state count of a faithful partial-bijection realization. The preserved initial question and predictions are in `01-frozen-inquiry.md`; the complete algebraic proof written before further acquisition is in `02-structural-proof-before-followup.md`.

## Exact recovered multiplication

The following is a coordinate arrangement constructed during the inquiry, not supplied in the ordinary table. Write aᵢⱼ for the native name at row i, column j:

| i / j | 0 | 1 | 2 |
|---|---|---|---|
| 0 | b1 | b2 | b3 |
| 1 | b4 | b5 | b6 |
| 2 | b7 | b8 | b9 |

The product is

**aᵢⱼ aₖₗ = aᵢₗ if j=k, and b0 if j≠k.**

Every product with b0 is b0. This formula specifies all 100 cells. The coordinate indices are newly introduced state labels; no coordinate meaning was assumed for native IDs.

Assign aᵢⱼ to the singleton partial bijection j↦i, assign b0 to the empty partial map, and compose with the right factor acting first. This assignment is injective and preserves all products. A two-state set has only seven partial bijections: one empty, four singleton, and two total. Therefore ten distinct native elements cannot be represented faithfully on two states; three states suffice and are minimal.

## Why the initial table already forces this structure

Put 0=b0 and e=b1. The complete initial e row and column give

eS\{0}={e,b2,b3},

Se\{0}={e,b4,b7},

eSe={0,e}.

Let x† be the unique public-law inverse of x. Set r0=e, r1=b2, r2=b3 and li=ri†. The inverse equations and eSe={0,e} imply that inversion bijects {e,b2,b3} with {e,b4,b7}, and that ri lj=e precisely when i=j; otherwise ri lj=0.

The nine products aij=li rj are all nonzero and distinct: ri aij lj=e, and applying the same two multipliers to any equal product akl forces i=k and j=l. Nine distinct nonzero products exhaust the nine nonzero native names. Associativity then gives the displayed multiplication formula. The proof establishes this from the initial 36 cells, even without using the additional public law x³=x².

There are two inverse pairings between {b2,b3} and {b4,b7}, followed by 4! possible assignments of {b5,b6,b8,b9} to the four remaining ordered state pairs. Every one of the 2·4!=48 assignments satisfies all public laws and all initial records. Distinct assignments give distinct native operation tables. The code verifies these 48 witnesses; the proof establishes that no further completion exists.

Thus the structural question was an unresolved implication before the proof. In contrast, the initial value of b2*b4 was logically underdetermined: 24 valid completions give b1 and 24 give b0. Both explicit countermodels were preserved before that cell was acquired.

## Further acquisition and resolution

These four requests were recorded after the structural proof and witness calculation, before their literal responses were inspected:

| Literal request | Literal response | Surviving labeled completions |
|---|---|---:|
| No follow-up yet | — | 48 |
| b2*b4 | b1 | 24 |
| b4*b2 | b5 | 6 |
| b4*b3 | b6 | 2 |
| b7*b2 | b8 | 1 |

The first response identifies the inverse pairing. The next three responses assign three of the four remaining native labels. The unused label b9 is consequently b7*b3; that cell was not requested. No claim is made that four further requests is optimal.

The reconstructed operation has idempotents b0,b1,b5,b9. The six other elements have square b0. The inverse pairs are b2↔b4, b3↔b7, and b6↔b8; the four idempotents are self-inverse. There is no global identity. The products b2*b4=b1 and b4*b2=b5 give a direct noncommutativity witness. These consequences are checked by `verify.py` and recorded in `verification-results.json`.

## What the ordinary table afforded; what was added

The supplied ordinary table already aligned both arguments against complete native indices. In particular, it made available the complete b0 and b1 rows and columns, repeated-value comparisons, the image sets eS and Se, and the short two-step calculation eSe={0,e}. Treating that table as a featureless list would misstate the supplied organization.

The following were built in the otherwise blank workspace: the symbols 0,e; the principal-image sets R,L; the inverse-indexed families ri,li; the products aij; the 3×3 coordinate arrangement; the partial-map interpretation; and a program enumerating the 48 compatible labeled tables. No graphical diagram was supplied or constructed. The coordinate table is an additional self-authored organization, and its design is part of this encounter.

The frozen structural and 48-completion conjectures were confirmed. No conjecture was silently replaced. The live possibility of additional non-matrix-unit structure was eliminated by proof; it was never established as a realizable alternative. No asymmetric prediction was made between the two unresolved inverse pairings.

This record supports statements about the actual supplied data, constructions, deductions, requests, and checks. It makes no elapsed-time, human-performance, or total-effort claim, and it does not compare its result with any graphical reader result.

## Exact accounting and access note

| Measure | Count |
|---|---:|
| Initial submitted cells | 36 |
| Follow-up submitted cells | 4 |
| Total attempted and charged | 40 |
| Successful records | 40 |
| Distinct acquired cells | 40 |
| Repeated requests | 0 |
| Invalid requests | 0 |
| Source A requests | 0 |
| Allowance remaining | 216 of 256 |
| Unacquired cells determined by proof | 60 |

Only role `comparison_b` was used. The common public schema was initially printed in full, exposing A's public section in addition to B's; this exceeded the instruction to read only the B section and is retained in the historical record. No A native value was requested or used. No source construction, private table, custodian file, graphical file, other comparison, prior Q184 work, or request attachment was read. The sole instrument file inspected was the explicitly permitted initial request array, copied unchanged.

The metadata files are literal CLI output; they were not obtained by reading a custodian ledger. Native verification against the complete private table is outside this encounter.

## Reproduction

Run using Python 3 and its standard library:

```sh
python /workspace/scratch/9c08d122ac26/q184v4/comparison-b/verify.py
```

This makes no native requests. It checks the request/response correspondence and SHA-256 hashes, constructs and validates all 48 initial completions, checks their distinctness, confirms the progressively surviving completion counts, validates all 40 acquired records against the unique final model, checks 1,000 associativity triples and all ten inverse and cubic-law conditions, and verifies the partial-map realization on all 100 argument pairs. It also enumerates the partial bijections on state sets of sizes zero, one, and two, obtaining 1,2,7.

## Files

All files are in `/workspace/scratch/9c08d122ac26/q184v4/comparison-b/`.

| Purpose | Files |
|---|---|
| Initial supplied table | `initial-table.md` |
| Historical inquiry and proof | `01-frozen-inquiry.md`, `02-structural-proof-before-followup.md` |
| Exact initial requests and responses | `initial-requests.json`, `initial-records.jsonl`, `initial-acquisition-metadata.json` |
| Exact further requests and responses | `followup-requests.json`, `followup-records.jsonl`, `followup-acquisition-metadata.json` |
| Runnable mathematics | `classify_initial.py`, `verify.py` |
| All 48 derived initial completions | `derived-initial-completions.json` |
| Explicit incompatible labeled completions | `logical-underdetermination-witnesses.json` |
| Complete formula-derived table | `derived-complete-table.json`, `derived-complete-table.md` |
| Machine-readable results | `initial-check-results.json`, `verification-results.json`, `query-accounting.json` |
| Artifact integrity | `artifact-manifest.json` |

The derived table marks each of its 100 cells as acquired or deduced. It is not presented as a native response file.
