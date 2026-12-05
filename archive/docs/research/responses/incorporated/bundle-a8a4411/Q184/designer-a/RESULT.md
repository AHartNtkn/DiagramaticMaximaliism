# Designer A: four path rows fail as a quotient and succeed as a faithful action

## Result and scope

From **74 native evaluator requests, representing 73 distinct cells**, this investigation constructs twelve distinct permutations of four states. Those twelve permutations preserve the identities of all twelve native elements and determine every one of the source's 144 compose cells and twelve inverse cells. The reconstruction uses the declared group laws and 72 inspected cells; one later native query checks an unqueried product calculated by the working sheet, and one repeated native query completes a changed-reader-resource control.

The four states themselves do **not** support the native operations as a quotient. Two elements of one state can have inverses in different states. Two right arguments in one state can produce different output states for the same left argument. A four-state action and a quotient with four native elements are distinct constructions. All claims below are proved or exactly checked by the supplied standard-library programs; no private native table or source generator was inspected during this investigation.

## Actual formation of the question

The frozen initial sheet was made from the schema before viewing values. It placed every identifier by its printed order, gave every visible native record its argument/result roles, and marked missing records as uninspected. The initial 24-cell allocation reserved the six-cell first half of inverse inputs and then admitted the first eighteen compose tuples. Its files were hashed and delivered to the root before the first image view. The root reported that the independent reader had already recorded a question before authorizing the designer's first view. The independent reader's findings and the symbolic investigator's work remained withheld from this designer.

On `initial.png`, the repeated labels permit the path a00→a01→a02→a00 under compose(a01,−), while the next inspected compose arrows form three disjoint fragments a03→a06, a04→a08, a05→a07. The inverse panel fixes a03 and joins a04 to a06 and a05 to a09. Those particular visible incidences selected the inquiry: complete the four triples and determine how inversion joins them. The original identifier-order drawing obstructed repeated path following, so the designer copied the records into aligned paths in `paths_pretest.png`. This was an actual intermediate working revision before testing the first prediction.

The first concrete guess, compose(a01,a06)=a09, was deliberately weak. It suggested joining the first and third unfinished rows by the visible inverse pair (a05,a09); there was no warranted preference among possible labels. Two complete lawful continuations H and K agreed on all 24 initial cells but returned a09 and a10 for this test. Their exact tables, initial evidence checks and exhaustive law checks were frozen before the native request. The test returned a09. This confirms that cell only. The completion batch subsequently refuted H as a complete source: it predicted inverse(a10)=a10, while the native source returned inverse(a10)=a07. K was already refuted by the first test. Both rejected complete continuations are preserved.

After eleven more native requests, the completed path worksheet made the inverse failure directly inspectable. Comparing two inverse cards from the same row supplied a counterexample. That led to the revised construction: preserve the original twelve elements as transition labels acting on the four rows, and ask whether the twelve transitions remain distinct. The designer recognized the established coset-action construction at that point and derived its necessary properties. The figure did not invent that mathematical theory or select the question without judgment.

The substantive native result comes from the additional 36 representative-product records and the exact comparison of twelve four-state actions. It is not inferred from the first weak guess's success. The final four-state worksheet was then used to calculate an initially unqueried native product, which was frozen and checked by a literal query.

## Complete proof

Write xy for compose(x,y), x⁻¹ for inverse(x), e=a00 and r=a01. This is notation for the supplied operations; it introduces no commutativity assumption.

### 1. The four path rows are exact equivalence classes

The inspected records give rr=a02 and r(a02)=e. Hence r³=e by associativity. For L(x)=rx, associativity gives L³(x)=x for every native x.

If L(x)=x, multiply on the right by x⁻¹. The public laws yield r=e, contradicting distinct identifiers. If L²(x)=x, apply L to get L³(x)=L(x), so x=L(x), the same contradiction. Thus every L-path has exactly three distinct elements before returning.

Define x∼y exactly when y=rᵏx for some k∈{0,1,2}, with r⁰=e. This is reflexive by k=0, symmetric by replacing a nonzero k by 3−k, and transitive by adding exponents modulo three. Its classes are precisely the three-step paths. The twelve inspected L-records give:

| State name | Its three native members, in L-path order |
|---|---|
| C0 | a00, a01, a02 |
| C1 | a03, a06, a09 |
| C2 | a04, a08, a10 |
| C3 | a05, a07, a11 |

Every native identifier belongs to exactly one listed set. Row identity is this equivalence relation; it is not identity of native elements. The name C0 does not denote the native element a00.

### 2. Inverse does not descend to the row classes

The native records give a03⁻¹=a03 and a06⁻¹=a04. Their arguments both belong to C1, while the results belong to C1 and C2. Therefore no function I on the four classes can satisfy I([x])=[x⁻¹] for every x.

For completeness, inversion is involutive under the declared laws: if p and q are two-sided inverses of x, then p=p(xq)=(px)q=q. Since x is a two-sided inverse of x⁻¹, this uniqueness gives (x⁻¹)⁻¹=x. That law licenses the word “pair” for an inverse arrow; it does not license preserving a path row.

### 3. Binary compose also fails on the row classes

The action acquisition records give a03·a00=a03 and a03·a01=a05. The right arguments a00 and a01 both belong to C0, and the left argument is identical in the two products. The results belong to C1 and C3. Thus no binary operation of classes can satisfy [x]⋆[y]=[xy] for all native x,y. The right-action cards for a00 and a01 visibly differ even though those two native labels belong to one row.

### 4. Right composition nevertheless acts on the four classes

For fixed native y, let ρy([x])=[xy]. If x′=rᵏx, then x′y=(rᵏx)y=rᵏ(xy), so x′y∼xy. Thus this definition is independent of the chosen member x of the input class.

Right composition by y⁻¹ reverses right composition by y: (xy)y⁻¹=x(yy⁻¹)=x, and the corresponding equation holds in the other order. Hence ρy is a permutation of the four classes, with inverse ρ(y⁻¹).

For native x,y,z, first applying ρx and then ρy sends [z] to [(zx)y]=[z(xy)]. Therefore

**ρ(xy) = ρy ∘ ρx**, where f∘g means first apply g, then apply f.

This order matters. The program and sheet explicitly use the first native operand's card first and the second operand's card second. It would be an error to reverse the cards because of a different function-composition convention.

### 5. The action distinguishes all twelve native elements

For each y, its action was evaluated on the four representatives a00,a03,a04,a05. The twelve identity-row products were already in the initial batch. The other 36 products were acquired literally. Replacing each result identifier by its proved row membership yields this exact table. A tuple lists the destination state indices for C0,C1,C2,C3, in that order.

| Native label y | ρy destinations |
|---|---|
| a00 | (0,1,2,3) |
| a01 | (0,3,1,2) |
| a02 | (0,2,3,1) |
| a03 | (1,0,3,2) |
| a04 | (2,0,1,3) |
| a05 | (3,0,2,1) |
| a06 | (1,2,0,3) |
| a07 | (3,1,0,2) |
| a08 | (2,3,0,1) |
| a09 | (1,3,2,0) |
| a10 | (2,1,3,0) |
| a11 | (3,2,1,0) |

`verify_action.py` checks that each tuple is a permutation and checks all 66 pairs for inequality. Consequently y↦ρy is injective. Given native x,y, the action law says that the actual product's tuple is obtained by following x then y. Injectivity makes the native result the unique label with that tuple. For inverse(x), invert x's permutation and decode its unique label. These operations reconstruct all 156 native cells. The program checks agreement with every one of the 72 acquisition records and independently checks all declared laws on its reconstructed table.

This is the exact scope of the reconstruction proof: the public laws and those 72 literal native records uniquely determine the table. The program did not need the custodian's complete table to reconstruct it. A later comparison against the committed table, if made by the root after release, is a separate verification phase.

### 6. A performed working-sheet calculation

On `action_cards.png`, the designer copied the a06 and a07 cards conceptually and followed four labelled paths:

| Input | After a06 | After a07 |
|---|---|---|
| C0 | C1 | C1 |
| C1 | C2 | C0 |
| C2 | C0 | C3 |
| C3 | C3 | C2 |

The destinations (1,0,3,2) match a03. The equation compose(a06,a07)=a03 was frozen before querying that cell. The literal evaluator returned a03. `working_composition.png` records the performed path-following operation; it was saved before the native test and visually inspected afterward. The path operation itself had already been performed on the displayed action-card sheet and recorded in `inspection_03.md` before the test.

The runnable calculator performs either operation from these twelve cards, with no native evaluator call:

```sh
python calculator.py compose a06 a07
python calculator.py inverse a07
```

The returned values are a03 and a10 respectively. The program also prints the exact state traces used for decoding.

## Finished changed-resource control

The reduced reader receives only the public laws, all twelve L-records, and a03⁻¹=a03. `resource_reduced.png` depicts exactly this resource. The question remains whether inverse is a function of row identity.

Two complete lawful definitions agree on all thirteen retained records. P is the explicitly labelled product of addition modulo three with addition on two binary coordinates; inverse preserves each of its four rows. Q is the reconstructed native table; inverse fails to preserve row identity. Every declared law and retained record was checked for both complete tables. Their distinguishing prediction is inverse(a06): P returns a09 in C1, Q returns a04 in C2.

The extra native request was performed and returned a04. Together with retained a03⁻¹=a03 and the two arguments' C1 membership, it proves the counterexample and finishes the reopened inquiry. The original designer had already seen inverse(a06), so this is honestly recorded as a changed reader resource and one repeated charged evaluator request, not a second blind discovery. `resource_control_result.json` records the completed inference. No claim that this single extra cell alone establishes action faithfulness is made.

`resource_restored.png` is a later replay of that finished control. It places the retained inverse(a03)=a03 card beside the restored inverse(a06)=a04 card, with the identical input row C1 and distinct result rows C1,C2 printed explicitly. The earlier `resource_reduced.png` and this later sheet give the complete before/after depiction. The restored sheet consumed no new native request.

## Working operations and what they preserve

The physical resource is the supplied printable SVG/PNG sheets. No specialized editing application is required to repeat the moves; one can annotate copies or cut out printed cards. The complete online-free operation guide is `WORKING_GUIDE.md`.

Copying a record must preserve its operation name, ordered argument list, literal result, and native identifier equality. Tracing joins a result name to an equal argument name; it does not join unlabelled line crossings. Reordering all copies by one written identifier permutation preserves identity and native roles but changes no source values. A mark proposing equality, row membership, or a predicted result must be visibly distinguished from a queried fact until justified. A native query supplies a literal additional cell and is recorded in the ledger.

The derived action cards have a new proved convention: their endpoints denote equivalence classes, and a whole card is labelled by one native element. Composing cards follows class labels through two maps. It does not replace native elements by equivalence classes. Inverting a whole permutation card is legitimate; applying native inverse to an arbitrary class member and keeping only the resulting class is not.

## Inventions, recognition and limits

The designer's choices were: the small-half-first cap allocation; identifier-order tracks; copied path rows; the four chosen path starts; the weak a09 label guess; a familiar four-point permutation family for explicit pre-test continuations; the attempt to use row identity; the recognized right-coset action as a repair; the four representative choices; the card layout and decoding move; and the reduced-reader control with a direct-product alternative. These are human-style mathematical and graphic judgments, not an algorithm supplied by the method or concealed in the renderer.

The recognized mathematics includes group axioms, permutation composition, iteration, equivalence classes, coset actions, inverse uniqueness, direct products and faithfulness. Necessary claims for this source have been derived above or checked over the complete finite models. No classification of groups of order twelve, theorem selected by the source custodian, or source-generation rationale was used.

The first picture did not force the question or its answer. A symbolic investigator with the same records can trace the same names and use the same group ideas. The figure's additional operation is the concrete copying, alignment, card composition and inverse-card comparison documented in the intermediate sheets. No superiority over a symbolic investigation, no universal discovery algorithm, and no aggregate effort bound follows from this case. Independent reader and symbolic comparisons are separate records held by the root and were not available while these claims were formed.

## Accounting

| Acquisition phase | Requests | Cumulative |
|---|---:|---:|
| Input-only initial batch | 24 | 24 |
| First frozen prediction test | 1 | 25 |
| Complete L-paths and inverse cards | 11 | 36 |
| Three additional representative-product rows | 36 | 72 |
| Calculator-derived product check | 1 | 73 |
| Reduced-resource extra observation, repeated cell | 1 | 74 |

There are 73 distinct acquired cells: 61 compose cells and twelve inverse cells. The final inverse(a06) request repeats a cell from the completion phase. The limit is 128; 54 requests remain unused. The copied native ledger, all exact request files and all literal record files are supplied. Native cells inferred by proof are not falsely counted as queried cells.

Before the final audit/replay, the principal computational passes deserialized cached records as follows: initial renderer 24; comparison-model construction 24; pretest path renderer 24; completed path renderer 36; action-card construction 72; action verification 72; working-move drawing 72; reduced-resource construction 72. This is 396 cached record deserializations, separately from three direct single-record textual inspections. The later restored-control drawing reads fourteen cached records. Seven distinct figures were visually inspected; the cognitive effort of those views and comparisons is unmeasured. Final audit and replay costs are recorded separately in `audit.json`, `replay_report.json` and `accounting.json`; they are not added to native acquisition.

The initial model search checked four complete candidate label assignments, each against 144 closure cells, 1,728 associative triples, 24 identity equalities, 24 inverse equalities and 24 evidence equalities. Action verification checked twelve permutation conditions, 66 pair inequalities, decoded 144 compose results and twelve inverse results, matched 72 evidence records, and checked 1,728 associative triples plus 48 identity/inverse equalities. The control checked two complete models with the same law checks and thirteen evidence equalities each. These calculations are explicitly distinct from rendering and native evaluator access.

Schema reading, source selection, source generation, mathematical recognition, layout design, text and code composition, proof, visual inspection, reader training, independent reviews and cognitive effort are not bounded by the native-cell budget. The root reports source generation and other investigations separately. There is no aggregate runtime or invention-effort claim.

## Reproduction

Python uses only its standard library. SVG rasterization uses Inkscape. `replay_all.py --output-dir PATH` rebuilds every figure and verifies the models and calculator from cached records without calling the native query program or writing its ledger. It writes fresh verification reports to PATH and preserves the historical files. The frozen `build_initial.py` remains unchanged and should not be rerun to acquire the initial batch; `replay_initial.py` is its safe cached-record replacement. See `WORKING_GUIDE.md` for precise commands and required files.

The performed offline replay regenerated all seven SVG figures and seven PNGs byte-for-byte, regenerated the two initial comparison tables and the action/control data identically, and left every historical file and the native ledger unchanged. The final audit matched all 74 logged requests and literal responses, verified all forty hashes across the six chronological freezes, and matched all 74 acquired responses against the reconstructed table. These checks are recorded in `replay_report.json` and `audit.json`.
