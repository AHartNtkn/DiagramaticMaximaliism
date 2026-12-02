# Q100 — Manipulative epistemology and unified fixed-candidate auditing

**Request:** `Q100-request-01`  
**Result:** Exact interface hierarchy, sharp conditional trade-off theorems, counterexamples to unrestricted formulations, and one complete finite rational auditor with a standalone verifier.  
**Validation:** Public tests, adversarial rejection and the blind post-freeze holdout passed; the first holdout attempt matched all 111 committed checks with every frozen file unchanged.  
**Complete proofs:** [PROOFS.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/PROOFS.md)\
**Input and certificate contract:** [SCHEMA.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/SCHEMA.md)\
**Full replay:** `python3 -I run_all.py`

## 1. What is established

The four access levels form a strict hierarchy **as classes of explicitly specified experiments**. Every candidate satisfies non-strict refinement; small models separate every adjacent level, and a ten-state model has all three strict inclusions. The relevant qualifications are proved, not left as open questions:

- If endpoint access permits choosing every finite command word, prefix queries recover every finite trace. A strict E1/E2 separation requires an explicit restriction on that endpoint interface.
- A finite labelled transition graph can statically specify every interactive experiment. Separation from a fixed observation is meaningful; separation from every possible static figure needs additional resource restrictions.
- Recovering every fact constant on response classes requires reproducible experiments or access to the declaration. Pairwise distinguishing words alone do not guarantee a reset-free learning policy.
- A total complete auditor for arbitrary program-specified infinite candidates would decide halting. The executable completeness theorem is for every valid declaration in the explicit finite rational language, not for unlisted continuous states or arbitrary programs.

The implementation uses the same expression interpreter, graph algorithms, symmetry calculations, rational arithmetic and product order for every candidate. It contains no mathematical-domain selector.

| Q100 obligation | Resolution |
| --- | --- |
| Manipulable multi-view model | Ambient/legal states; native interface; ordinary actions; visible statuses; repair; extended projections; explicit edits, lifts and anchors; observation and cue vocabulary |
| Strict epistemic hierarchy | Exact equivalences, refinement proof, minimal adjacent examples and combined strict example |
| Invariants and accidental cues | Complete invariant atoms, observation-factorable invariant atoms, every cue/start refutation or non-exposure result, semantic warrant and actual cue-access checks |
| Path memory and walls | Trace distinctions, finite base-return and noninjectivity witnesses, exact finite edge cuts; continuous hypotheses stated separately |
| Absorption and conditioning | Exact restriction monotonicities, normalized midpoint penalty, Euclidean dimension penalty, distinct finite and continuous drag quantities |
| Quotients and repair | Necessary and sufficient kernel conditions, typed commuting squares, positive product lens and counterexamples |
| Lift ambiguity | Exact request-stabilizer/orbit criterion and a separate check of the supplied put's equivariance |
| Pareto comparison | Exact product preorder, dominated and incomparable examples, no inference about unlisted alternatives |
| A/L/E/U and table audit | Exact declared finite-pipeline partition and syntactic runtime lookup audit, with explicit limits |
| Executable deliverables | Complete producer, standalone verifier, schema, proofs, public probes, tests, forgeries and freeze/replay infrastructure |

## 2. Exact epistemic hierarchy

Let C be the legal states, O the actual reader output, and A the ordinary-command alphabet. Commands have visible status in `{ok,refused,error}`; unsuccessful commands leave the state fixed. Coupled edits form an additional alphabet B. State indices printed in certificates do not become reader observations.

Define:

\[
\begin{aligned}
x\sim_0 y &\iff O(x)=O(y),\\
x\sim_1 y &\iff O(x)=O(y)\ \land\
\{O(z):z\in\operatorname{Reach}_A(x)\}
=\{O(z):z\in\operatorname{Reach}_A(y)\},\\
x\sim_2 y &\iff \text{all words over A give equal visible traces},\\
x\sim_3 y &\iff \text{all words over A and B give equal visible traces}.
\end{aligned}
\]

E1 retains only the initial output and the **unlabelled reachable-output set**. It discards order, timing, multiplicity and command/result correspondence. Let \(\mathcal E_i\) be the Boolean algebra of unions of \(\sim_i\)-classes. Then

\[
\sim_3\subseteq\sim_2\subseteq\sim_1\subseteq\sim_0,
\qquad
\mathcal E_0\subseteq\mathcal E_1\subseteq\mathcal E_2\subseteq\mathcal E_3.
\]

Equal traces imply equal initial outputs. Every reached output on one side is produced by a successful word; the same word on the other side has the same statuses and output. This proves the middle inclusion. The other inclusions follow from inclusion of experiments. A task T factors through a response partition exactly when \(\sim_i\subseteq\ker T\).

### Strict witnesses

| Boundary | Model | Lower-level equality | Certificate |
| --- | --- | --- | --- |
| E0/E1 | x,y,z with O=(0,0,1); a exchanges x,z and fixes y | x,y both show 0 | a reaches output 1 from x; no word reaches it from y |
| E1/E2 | Same observations; a cycles x→y→z→x | x,y both have `(0,{0,1})` | a ends with outputs 0 and 1 |
| E2/E3 | States (b,h) in `{0,1}²`; ordinary actions identity; O=(b,bh); coupled edit toggles b | (0,0),(0,1) have every ordinary trace equal | Same edit yields (1,0),(1,1) |

The first two are minimal under the stated successful-output conditions. The four-state coupled example is minimal when two identical source-view values change to the same requested new value and yield different target observations. Visible acceptance/refusal permits two-state witnesses for the last two boundaries; PROOFS states and proves those different minima. Disjoint union of the three successful-output examples gives a ten-state model with all inclusions strict.

If an alternative E1 reader may choose every finite word and inspect its endpoint, querying every prefix recovers the corresponding trace. With aligned status visibility this alternative E1 equals E2 in distinguishing power. The strict theorem therefore uses the explicit coarser E1 above.

The partitions classify complete experiment-response functions. With reset, finitely many distinguishing words separate the finitely many response classes. Without reset, an early command can merge hypotheses. PROOFS gives a four-state counterexample in which pairwise trace separation exists but a particular class union has no guaranteed single-run decision policy.

### Invariants, warrant and availability

An equality-invariant is constant on every successful ordinary edge. Its atoms are the graph components after forgetting direction. Joining equal-observation states as well gives the atoms of invariants that factor through O. These can be strictly coarser; both partitions are reported.

A true cue p at x has a legal drag refutation exactly when

\[
\operatorname{Reach}_A(x)\cap\{y:p(y)=\mathrm{false}\}\ne\varnothing.
\]

The search is exhaustive and returns a shortest ordered path. A non-exposable cue remains marked unrefuted. Persistence, semantic warrant and observability are independent tests: the implication `test => meaning` must hold; meaning must factor through the semantic label; and raw cue availability requires \(\ker O\subseteq\ker p\).

The last condition prevents a hidden audit predicate from becoming visual evidence. Catalogue-minimal task certificates are distinguished from certificates whose cue truths are determined by the current observation. The report uses `Unavailable` where needed and includes a separate `cue_access_sound` coordinate. These checks do not silently enlarge E0. Full proofs are in PROOFS §§2–4.

## 3. Path effects and continuous scope

The finite auditor reports a base-return word when a path changes state while restoring a declared base projection. It records whether the output changes. If not, a further suffix may distinguish the endpoints; a different internal state index alone is not an epistemic distinction.

The public four-cycle has two states above each of two base values; two steps restore the base and change the lifted state. The reset alternative merges sources and gives a noninjectivity witness. A hysteretic latch is modeled by including its memory in the state: `(0,0) → (1,1) → (0,1)` returns the input to zero while retaining memory one. Such noninjective dynamics require a transition system, not solely a pseudogroup of partial bijections.

A genuine covering-space monodromy interpretation needs covering/lifting hypotheses. Likewise the computed wall report is the finite set of successful edges on which a cue changes. It is not a topological boundary: every subset of a discrete space has empty boundary. The continuous formula \(\Sigma\cap L=\bigcup_p\partial_L\{p\}\) and a lower-dimension conclusion require appropriate tameness and leaf assumptions. The program makes no claim about undeclared interpolation between finite endpoints. See PROOFS §§4–6.

## 4. Cross-viewpoint laws

### Exact conditioning and restriction

For displayed coordinates q and task T, define

\[
\Delta=\min_{T(x)\ne T(y)}\|q(x)-q(y)\|_\infty,
\qquad \mu=\Delta/2.
\]

Noise strictly below μ cannot produce two different task answers at one observed point, by the triangle inequality. At μ, the midpoint of a minimizing pair lies in both closed noise balls. Thus μ is the sharp supremal threshold, with possible ambiguity at equality.

Restricting C with q,T and metric fixed removes pairs, so Δ cannot decrease. Shrinking only M while retaining C,q,T preserves Δ. Rescaling q rescales the margin, so an unnormalized numerical absorption law is impossible.

The continuous legal-ball radius behaves differently:

\[
\rho_C(x)=\sup\{r:B_\infty(x,r)\subseteq C\}.
\]

For rational inequalities \(a_i\cdot z\le b_i\),

\[
\rho_C(x)=\min_{a_i\ne0}\frac{b_i-a_i\cdot x}{\|a_i\|_1}.
\]

Adding constraints strictly decreases this radius iff their smallest normalized slack is below the old radius; otherwise it is preserved. A nontrivial exact equality can give zero ambient ball radius while permitting intrinsic motion along its solution set.

The program's `drag_clearance` is instead the finite distance from a declared legal point to a declared illegal point. When M=C it is infinite because there are no declared illegal competitors, not because arbitrary continuous dragging is free.

### Unavoidable normalized midpoint penalty

Fix n≥2, task-distinct labels o,p₀,…,pₙ, and display L-infinity diameter at most one. Native midpoint absorption requires

\[
p_{i+1}=(o+p_i)/2.
\]

Induction gives \(p_i=o+2^{-i}(p_0-o)\), hence every such realization satisfies

\[
\mu\le2^{-(n+1)}.
\]

The bound is attained by o=0,p₀=1. A lower-absorption realization may place all n+2 labels equally spaced in [0,1] and implement successor through another declared operation, obtaining \(\mu=1/(2(n+1))\). This is strictly larger because \(2^n>n+1\). Increasing display dimension cannot evade the native-midpoint bound; every site remains on the line through o,p₀. The equations reduce independent placement parameters from `(n+2)d` to `2d`; anchoring the endpoints fixes all sites.

A separate native-dimension theorem states that N distinct sites with one common positive pairwise squared Euclidean distance have affine dimension N−1. Their displacement Gram matrix is \((s/2)(I+J)\), which is positive definite. A symbolic nonnative distance relation can instead be attached to labels on a line. Both penalties quantify over explicitly fixed native interfaces and resource classes.

The midpoint family gives a global frontier in the two-coordinate projection `(complete midpoint absorption, μ)`. Full-profile nondominance additionally requires checking the other coordinates. PROOFS §§7–8 supplies all proofs and exact grid/Voronoi formulas.

### Quotient and repair factorization

For surjective q:X→Q,

\[
T=\bar Tq\iff\ker q\subseteq\ker T,
\qquad
qR=\bar Rq\iff\ker q\subseteq\ker(qR).
\]

Define each induced value using a preimage; the corresponding kernel condition is exactly its well-definedness condition. Removing exactly the redundant encodings of a surjective semantic reading d requires \(\ker q=\ker d\).

The repair condition is independent of legal-state discrimination. Let X={a,b,c}, C={a,c}, R(a)=a,R(b)=c,R(c)=c, and q(a)=q(b)=0,q(c)=1. The legal reading is injective, but qR separates the quotient-equivalent inputs a,b; no quotient repair exists. Conversely, on X=A×H, projection q(a,h)=a and repair R(a,h)=(a,h₀) give exact quotient coverage, preserve the task and commute. There is no unconditional three-way impossibility.

A view square must be typed as \(\pi R=r\widetilde\pi\), with an ambient projection and view repair. The auditor checks every ambient state separately from PutGet, GetPut and PutPut. See PROOFS §§9–10.

### Lift-selection theorem

For request u=(s,t), let L(u) be legal anchor-preserving lifts, D the view-descending symmetry subgroup, and H the subgroup fixing both s and t. An equivariant selector on the request orbit exists exactly when

\[
\{y\in L(u):hy=y\ (h\in H),\quad gy\in L(gu)\ (g\in D)\}\ne\varnothing.
\]

Full transport of the admissible-lift relation reduces this to the usual H-fixed-lift test. Arbitrary anchors need not transport, so the stronger condition is checked. Nonempty L is insufficient: two lifts exchanged by a request-fixing reflection give an obstruction.

Existence of a selector also does not prove that the supplied implementation selects it. Every equation `g put(s,t)=put(gs,gt)` is checked independently. A regression example satisfies all three lens laws and selector-existence conditions while its chosen put is nonequivariant.

## 5. Exact non-scalarized comparison

The common comparison contract fixes the semantic universe and answers, obligation IDs, viewport, grid and declared coordinate interpretation. Invalid task decoding or mismatched contracts makes comparison unavailable. Identical identifiers are an author-supplied identification of mathematical obligations; the auditor does not prove external application equivalence.

The product order compares A, A∪L and A∪L∪E by set inclusion; runtime lookup freedom; uniformly distinguished semantic pairs separately at E0–E3; uniformly successful command capabilities; synchronization, coverage, cue-access and viewport flags; exact rational margins; displayed dimension; adequate modality IDs; and warrant/incidental-cue burdens. Null margins are not replaced with numerical scores.

Strict dominance requires every coordinate to be no worse and at least one better. An incomparable pair has explicit opposing coordinates. A defect need not admit a dominating repair; domination need not imply unsoundness; and an incomparable pair may be dominated by a third unlisted candidate. The auditor reports defects and supplied-menu dominance separately. A global non-improvability claim requires a quantified feasible-class proof. See PROOFS §11.

## 6. Public probes and observed results

All five bundles use the same programs. [PROBES.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/PROBES.md) derives the expected facts independently of audit outputs.

| Pair | Verified verdict | Main separating evidence |
| --- | --- | --- |
| Table-dependent / arithmetic diagonal | Arithmetic strictly dominates | Same states/task; E versus A and one runtime lookup versus none |
| Stationary / legal dragging | Dragging strictly dominates | E0/E1 witness, legal cue refutations and invariant atoms |
| Reset / four-cycle | Cycle strictly dominates | Equal E1; greater E2/E3 distinction; base returns and reset collision |
| Compact / spread coupled display | Incomparable | Absorption/synchronization oppose task/grid conditioning |

The fourth pair has these exact values:

| Coordinate | Compact | Spread |
| --- | --- | --- |
| Product-result law | A | E |
| All view squares commute | true | false |
| Task radius | 1/8 | 1/2 |
| Grid margin | 1/4 | 1/2 |
| Finite drag clearance | infinite | 1 |
| Signed Voronoi margin | 1/2 | 0 |
| Snapped task adequacy | false | true |

At spread's least commutation failure `(s,p,r)=(0,0,1)`, global repair changes r to sp=0. Projecting after repair gives zero; projecting first and applying identity view repair gives one. Compact excludes that illegal raw state, but its scaled display snaps all four legal states to one grid point. These are opposed exact coordinates, not a weighted score.

The fifth bundle has C={−1,0,1}, view x² and reflection x↦−x. At source zero and target radius one, lifts −1,+1 are exchanged by the request stabilizer. No fixed lift exists. Lens-law and selected-put equivariance failures are reported separately.

Some predicates in the coincidence catalogue require a richer reader than its raw observation. The final audit flags this and returns the smaller raw-reader certificate lists; a numeric/grid modality does not silently change raw E0.

## 7. Verification and assurance

The final pre-holdout run passed **20 regression/integration tests**, including actual isolated verifier acceptance, every law tier, malformed types, exact grid ties, negative Voronoi margin, empty C, hidden invariants, illegal drag exclusion, minimal hierarchy examples, anchor transport, selected-put equivariance, and hidden cue availability.

The public suite passed **504 exact checks** covering **149 literal expectation keys**, **5 bundles**, **9 candidates** and **4 comparisons**, under both `-I` and `-I -O`. See [reports/public_probe_results.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/reports/public_probe_results.json).

The adversarial suite passed **34 cases in both modes: 68 rejections and 10 positive controls**. It rejects illegal paths, false invariant/observability claims, bogus commutation, forged margins, erased modality failures, false Pareto claims, table-to-native promotion, fake fixed lifts, omitted diagnostics, Boolean/integer substitution, noncanonical rationals, duplicate keys and floating-point JSON. See [forgery_suite.py](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/forgery_suite.py) and [reports/forgery_results.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/reports/forgery_results.json).

| Calculation | Producer | Verifier |
| --- | --- | --- |
| Reachability/shortest successful words | BFS | Floyd–Warshall and ordered reconstruction |
| Trace equivalence | Pair-product BFS | Partition refinement |
| Shortest distinguishing words | Product paths | Pair-depth fixed point |
| Invariant atoms | Union-find | Undirected transitive closure |
| Minimal cue certificates | Subset enumeration | Bit-mask hitting sets |
| Raw cue availability | Equal-output predicate tests | Intersections over observation classes |

The reproducible independent-algorithm suite passed **1,796 one-command systems**, **5,832 two-command systems**, and **20,480 cue/task/observation declarations**. See [checker_algorithms_test.py](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/checker_algorithms_test.py).

Canonical JSON comparison is type-sensitive: Boolean true does not equal integer 1. The verifier recomputes every field and rejects missing or additional claims. A copied checker, input and report run without sibling files. Source inspection and optimized isolated execution confirm no production assertion statements, floating-point constants or nonstandard imports.

**Independence limit:** expression evaluation and several non-graph calculations are adapted from the producer. This is standalone recomputation with alternative algorithms in the listed areas, not a clean-room implementation or machine-checked proof of both programs. [CHECKER_REVIEW.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/CHECKER_REVIEW.md) discloses the common-code boundary. Finite exactness assumes sufficient resources; cue enumeration can be exponential and permutation-group closure factorial. Resource failures are never mathematical verdicts.

## 8. Freeze protocol

The required `engine.py`, `checker.py`, `PROOFS.md`, `SCHEMA.md` and public infrastructure were frozen before dispatching a fresh holdout generator. [FREEZE.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/FREEZE.json) commits **22 files**. Its SHA-256 is:

```text
af59e0b958574f4e647e15066016dc0a3a18f4b60ddc21c8a14f0a3a04d206fe
```

The first-run harness records attempt 1 before executing the producer, verifies in both isolated modes, and only then interprets committed expectations. Replay requires unchanged frozen bytes and the identical saved report, without overwriting the first-attempt record. [HOLDOUT_PROTOCOL.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/HOLDOUT_PROTOCOL.md) states the procedural blind separation and its limits: a fresh agent on a shared filesystem, not an external evaluation or OS confidentiality boundary.

### Blind first-attempt result

The fresh generator supplied an unseen pair with **12 ambient states and 8 legal states per candidate**, using independent rational coordinate scales and opaque declaration IDs. The parent first executed the frozen harness and only afterward read the held-out input, expected results and derivation. **Attempt 1 passed all 111 precommitted checks.** The checker accepted the report under both `-I` and `-I -O`; all 22 frozen-file hashes remained unchanged. No core edit, expectation adjustment or holdout retry occurred.

The three mechanisms use different coordinate factors: a freely toggled layout coordinate for the cue, a third coordinate for repair, and the displayed task-coordinate scale for quantization. The repairs change three separate declaration fields and leave the task, legal states, ordinary dynamics and raw observation fixed.

| Planted mechanism | Defective candidate | Repaired candidate |
| --- | --- | --- |
| Cue warrant and drag exposure | Cue is incidental at four true starts, has two false semantic implications, and has a one-command same-semantic refutation from every true start | Cue is warranted, observable, invariant and discriminative; no false implication |
| Multi-view repair | Both individual view repairs are retractions, but one view square fails at four ambient states | Both view squares commute on every ambient state |
| Quantization | Task radius `1/19` and positive grid margin `15/38`, yet four task-distinct pairs have equal snapped outputs | Task radius `1/2`, grid margin `1/2`, no snapped task collision |

The least commutation witness is ambient index 1: projecting after global repair gives `[0]`, while repairing the projected value gives `[149/23]`. Quantization collisions are exactly `[0,6]`, `[2,8]`, `[3,9]`, `[5,11]`. Both candidates retain exact finite clearance `5237/1702` and signed Voronoi margin `6/37`.

The repaired candidate strictly improves six comparison coordinates—synchronization, adequate modality set, task radius, grid margin, unwarranted-cue set and incidental-cue set—and worsens none. The verdict is `right_dominates`.

The holdout deliberately retains four layouts per semantic label, so exact coverage remains false. Its raw observation is injective, so all four epistemic partitions coincide. These are disclosed design properties, not suppressed failures or additional planted defects. A general auditor must permit such equality rather than force the strict hierarchy on every candidate.

Evidence is in [holdout/FIRST_RUN.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/holdout/FIRST_RUN.json), [holdout/COMMITMENT.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/holdout/COMMITMENT.json), the complete [audit report](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/holdout/audit.json), and the independently written [derivation](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/holdout/DERIVATION.md). The committed input SHA-256 is `2cfad256a5106643892339507c66e333240f26dc49abe59d1c072ca2893f53b4`; the committed expectations SHA-256 is `937b918d50f6e2fc9258a2c62edc109dacffad3b1e728fb977a2760480bad704`.

## 9. Relation to the pinned framework

The result follows the framework's presentation-relative interpretation of native operations and keeps semantic warrant, observation access, dynamics and resource budgets separate. Its A/L/E/U result is an exact priority classification of **declared finite postcondition pipelines**. It does not solve unrestricted Q56 package synthesis, certify uniform spatial locality, or infer whether an arithmetic formula historically came from a table. Runtime lookup freedom is a precisely defined syntactic property.

The [conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/docs/framework.md), [interaction overview](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/docs/domain-problems/interaction.md), and Q56/Q58/Q69/Q73/Q75/Q87/Q88/Q91 context were read at commit `8ac6da0`. PROOFS supplies the arguments used here; prior archival completion labels are not substituted for proof.

Every requested theoretical assertion is either proved under explicit hypotheses or disposed of by a counterexample/impossibility theorem. The executable result is complete for the stated finite contract. The unrestricted strengthening is refuted rather than presented as an unfinished implementation task.

## 10. Final replay and deliverables

After the blind first run, `python3 -I run_all.py` completed all five stages: freeze verification; the 20-test regression/integration suite; the independent graph/cue exhaustive suite; an unchanged holdout replay; and final freeze verification. The replay report is byte-identical to the first holdout report. [reports/REPLAY.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/reports/REPLAY.json) records the commands, return codes and complete captured output; [holdout/REPLAY.json](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/81bfa69e5fe6b47f6a1ce9ba9b43ab2dea265fb3/tools/engines/candidate_auditor/holdout/REPLAY.json) records all 111 repeated expectations. No failed or uncertain verification step remains.

The release includes every requested mandatory file, the original request, all public declarations and reports, the blind input and independently committed expectations, and all runners needed for reproduction. The optional HTML/SVG workbench was not needed for the theorem or audit obligations and is not included.

To replay after extracting the archive:

```bash
cd q100
python3 -I run_all.py
```

To audit and verify a new declaration:

```bash
python3 -I engine.py candidate.json report.json
python3 -I -O checker.py candidate.json report.json
```

The second command accepts a correctly diagnosed defective candidate and rejects a forged report. Candidate soundness remains explicit data in the verified report.
