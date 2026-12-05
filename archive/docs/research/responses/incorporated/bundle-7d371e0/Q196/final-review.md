# Final independent mathematical and requirement audit

## Verdict

**Pass.** The corrected `Q196-resolution.md` meets the mathematical, semantic-design, independent-application, figure-readback, control, and baseline obligations of `Q196-request-02.md` within its stated scope. No essential mathematical or implementation issue remains open in the audited result.

This audit was performed by the agent that implemented the independent checker, after that checker had already derived and verified the five parent-produced cases without reading the applying designer's results. For this final review, the designer's derivation, fixture-author audit, and reviewer prediction/readback were also inspected. This is an independent verification path within the same session, not an external human review.

The final `verify_all.py` run passed. The protocol, native inputs, original designer output, reviewer prediction, reviewed PNG, and native-image inspection record retained their historical bytes. Final archive assembly and its manifest are packaging steps performed after this review; the review does not infer their completion from the mathematical checks.

## Corrections required during this audit

Three concrete delivery issues were identified and corrected before this verdict:

1. **Clause-optimizer scope.** Section 2.2 initially described sound candidate clauses as a general input to the implemented finite routines. The implemented clause optimizer instead generates capacity and minimal forbidden-subset clauses from downward-closed Boolean request families. The report now states that interface explicitly, distinguishes it from the general set-cover theorem, and the routine rejects unsupported families with `ValueError`.
2. **Optional rendering dependency.** Full verification initially queried the PyMuPDF version unconditionally, which would make it a dependency even when no PNG was regenerated. The version lookup now tolerates its absence; Matplotlib and Pillow remain required by the native-image checks, and PyMuPDF is required for the stated image-regeneration path.
3. **Dependency-file reference.** The referenced `requirements-render.txt` was added with the versions used for the delivered artifacts.

No numerical result changed because of these corrections. The main report was not edited by this reviewer.

## 1. Theorems and optimization claims

| Claim | Audit finding |
|---|---|
| Decision sufficiency, equation (1) | Correct. Equality of displayed information must imply equality of the required decision. The proof constructs the readout on the image of the display map, and a same-display/different-decision pair refutes sufficiency. It does not prove that the display's native interpretation is correct. |
| Projected join, equation (2) | Correct. Every feasible tuple satisfies all its projected facts. A converse requires an exact joint-scope condition; the report explicitly restricts assertions to the declared query domain when appropriate. |
| Minimum coordinate refutation, equation (3) | Correct. A refuting coordinate set intersects every disagreement support between the false query and a feasible tuple. Minimum hitting sets give globally minimum arity, including all ties. Inclusion-minimality alone is correctly distinguished. |
| Minimum exact clause bases | Correct under the soundness hypothesis and declared query universe. Covering every infeasible query is necessary and sufficient. The executable result is explicitly minimum within its generated clause family and unit clause costs. It is not claimed to minimize every possible formula or human reading effort. |
| Proper projection bases | Correct. Staffing needs its four triple projections if only proper nonempty coordinate subsets are allowed. Each telemetry policy has the stated three tied minimum three-projection bases. Permitting the full four-coordinate projection changes the optimum to one, as the report states. |
| Directional transfer | Correct. Set inclusion gives approval implication; the displayed difference gives its converse counterexample. Swapping accounts reverses the written inclusion while preserving the different native access costs and quantifiers. |
| Decisions under unresolved grounding | Correct. Agreement of all surviving interpretation decisions suffices without identifying the interpretation. An empty family is treated as inconsistent premises, not as vacuous approval. |
| Minimum observation plans, equation (4) | Correct for the stated deterministic, unit-cost observation family. One fixed installation persists through a branch. A repeated test adds no information, so a finite bound by the number of available tests is justified. Indistinguishable installations with unequal decisions prove impossibility. |

The independent checker validates observation optimality by bounded-depth decision-tree feasibility, separately from the producer's recurrence. Its exact native predicates use injective worker assignments and binary Gaussian elimination, separately from the producer's worker-choice products and receiver ambiguity groups. It imports neither the producer nor its helpers. See `checker.py`, `checker_tests.py`, and `verify_all.py`.

## 2. Meaning, grounding, and discovery

The new pair supplies different native configuration spaces and different service predicates. Staffing asks whether an assignment exists that completes every requested job. Telemetry asks whether the native received pair uniquely determines every active channel bit for every permitted message, with the active-channel list known. The common Boolean request coordinates are derived from the stipulated identity of client request roles and the installation evidence. They do not identify worker assignments with bit valuations or equate the native services as physical quantities.

The report does not silently replace universal recovery with success on one message. It also does not replace a guarantee for a fixed installation with existence of some favorable installation. Its conditional panels retain every grounding-compatible dictionary and then group dictionaries only when their complete admission decisions agree.

The distinction between native channel recovery and a dictionary-independent client-labelled decoder is essential. It is now explicit in the report, the readback, and the reader. The original native input promises channel-bit recovery. After the hypothetical Willow `(1,0)` observation, Maple–Pine admission is settled although a single client-labelled decoder can remain undetermined. The preserved reviewer prediction needed that scope clarification; its admission decisions did not change. Reporting this clarification preserves the evidence rather than rewriting the original prediction.

The discovery claim is appropriately limited. The frozen procedure separates proposed meanings from proposed claims and guides a designer to test their decision consequences. The independent designer was given native service descriptions, a real admission purpose, and grounding; it was not given the derived request tables, a selected query, a dictionary, or the final figure. It derived individual coverage and capacity, exhibited their inadequacy for named requests, and changed to quantified joint-request feasibility and directional transfer. Thus this application is not merely a dictionary search inside a supplied common representation. It is also not evidence of an automatic interpreter or success on every mathematical pair.

The retrospective fixture-author audit is correctly distinguished from a sealed anticipated prediction. Recorded hashes establish file identity; the report does not treat hashes alone as proof of chronology. Separate model contexts establish the reported within-session transfer and figure use, not human validation or a measured success rate. See `PROTOCOL.md`, `designer-derivation.md`, `fixture-audit.md`, `reviewer-prediction.md`, and `reviewer-readback.md`.

## 3. Numerical and finite-control audit

All following counts agree with independent recomputation:

| Quantity | Checked result |
|---|---:|
| Original staffing assignments / feasible requests | 21 / 11 |
| Native telemetry configurations / feasible active sets | 81 / 10 |
| Complete decoder certificates / collision certificates | 10 / 6 |
| Candidate bijections / grounded installations / distinct policies | 24 / 6 / 3 |
| Robust approvals / certain rejections / unresolved original requests | 8 / 5 / 3 |
| Dictionary/request decisions | 96 |
| Staffing projection-join sizes: singleton, all pairs | 16, 16 |
| Telemetry projection-join sizes: singleton, all pairs | 16, 12 |
| Staffing displayed-clause candidates / minimum basis size | 5 / 1 |
| Telemetry displayed-clause candidates / minimum basis size | 4 / 2 |
| Maple–Pine minimum worst-case observations | 1, uniquely Willow first |
| Complete-policy minimum worst-case observations | 2; all three non-Birch first tests are optimal |
| Selected-query / whole-policy memo states | 7 / 7 |
| Memo states summed separately over all 16 query searches | 34 |
| Sable unavailable: staffing assignments / requests | 5 / 5 |
| Sable restricted to Birch: staffing assignments / requests | 9 / 8 |
| Hypothetical Willow `(0,1)`: installations / policies / robust approvals | 2 / 1 / 10 |
| Hypothetical Willow `(1,0)`: installations / policies / robust approvals | 4 / 2 / 9 |

The two staffing premise changes are different and retain their different counts. Both reverse the original implication; the Birch-only restriction preserves maximum group size two. The redescription transports every native evaluation, calibration, dictionary, decision, and optimal observation plan through the invertible receiver transformation `(P,Q)=(L+R,R)`. In particular, Birch's numeric calibration changes from `(1,1)` to `(0,1)`. Both hypothetical new observations remain labelled as hypothetical.

## 4. Supplied portions/amplitudes diagnostic

The contribution map and its square-root inverse are correct. The uniqueness proof for coordinatewise, monotone, endpoint-fixing maps preserving the complete budget law is valid: boundary triples make the three transformed functions equal, the full law gives additivity, and monotonicity extends rational equality to the interval.

The raw-pair feasible triangle is a strict subset of the quarter disk. The stated `(2/3,2/3)` witness and its third amplitude `1/3` are exact. The full triples under literal identity intersect only at the pure states; the report does not confuse this fact with the projected inclusion.

The figure keeps the requested numbers fixed while changing their meaning, and the report separately explains how the point moves when a native state is fixed instead. An interior calibration distinguishes only the declared candidates and is conditional on independently available paired access. No calibration is claimed to have been performed. The 2,401-point grid is auxiliary finite checking; the continuous claims have algebraic proofs. This supplied example is correctly excluded from the independent discovery evidence. See `control-derivation.md`, `control_check.py`, and `figures/control.png`.

## 5. Cost and baseline audit

The construction ledger correctly reports 42 staffing labels, 336 request/assignment checks, 162 telemetry-equation evaluations, 405 native XOR accumulations, 81 receiver-group insertions, and 1,296 active-list comparisons in the stated implementation. It does not mislabel these as complete instruction counts or cognitive costs. Additional grounding and future-observation evaluations are explicitly excluded from the telemetry census rather than presented as free.

Both native diagram constructors were fixed before the common-coordinate derivation and retain complete native data. The assignment grid preserves distinct assignments with the same served set; the receiver atlas preserves all 81 messages, native active lists, outputs, and multiplicities. The prepared common table and the shorter exact formulas are admitted as fully sufficient baselines. The comparative figure claims no additional decision information or demonstrated speed advantage. Every cross-account method must pay for the quantified service interpretation and installation reasoning. This satisfies the requested comparison without artificially weakening the baselines.

## 6. Verification and requirement closure

The reviewer inspected the actual transfer and diagnostic PNGs. The earlier fresh figure-only reviewer recorded its prediction before native disclosure, and its saved figure and prediction hashes still match. The final integration run independently reproduced the producer, designer, and control results and passed:

- all five exact parent cases and complete redescription/premise/grounding controls;
- twenty checker tests, including eighteen corruption rejections and rank/image agreement for all 689 binary matrices with row and column counts zero through three;
- 208 decoded panel/request decisions from the delivered comparative SVGs;
- all 25 staffing-grid cells and all 81 telemetry words at their rendered native coordinates;
- 64 named-request/scenario interactions and 20 cardinality-use interactions in the actual reader script;
- frozen-file preservation and source/data/figure consistency of the delivered HTML.

The supplied prior archive has the reported 587,572 bytes and Git blob `faa1dc5c626350feff573fce611491bec2b5c2e3`. The two referenced README texts at the supplied commit support the report's limited comparison: the shared-command engine requires common command names and a supplied common-quotient interpretation; the view-dictionary engine states that selecting the lawful interpretation class, query, and observable probes is a separate design decision.

The request's essential obligations are covered: consequential comparison design, a plausible insufficient basis, native evidence motivating a changed basis, unresolved but actionable interpretations, directional transfer, a prediction-first usable figure, native readback, exact redescription and substantive controls, an attainable separating observation, decisions invariant across unresolved bridges, and fair complete baselines. The remaining physical installation uncertainty is an input premise that has been characterized, not an unfinished mathematical task.

Reproduce the audited result from this directory with:

```sh
python3 verify_all.py
```

The recorded result is `verification/summary.json`. The theorem and implementation scope qualifications above are part of the passing result and must be retained.
