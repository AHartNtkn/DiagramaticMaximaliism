# Independent applying-designer derivation

## Scope and order

I read only `PROTOCOL.md`, `inputs/transfer-native.md`, `inputs/transfer-native.json`, and `inputs/transfer_native.py` before beginning this derivation. No anticipated solution, other agent output, or surrounding project material was consulted. The native specifications and commissioning observation are stipulated, not measured.

## Baseline constructions fixed before common coordinates

These are chosen from each source's own evaluation interface and service promise. They do not require identifying clients with channels.

### Staffing baseline: the complete assignment grid

Use a 5 by 5 grid. Its row labels are Rowan's native choices (`idle`, Birch, Maple, Pine, Willow); its column labels are Sable's native choices in the same order. A cell denotes exactly the function given by its row and column, not a request set. Exclude the four cells in which both workers receive the same non-idle client. Every remaining cell is an admissible native assignment. Print its two worker-to-client assignments in the cell, with `idle` explicit. The service test for a requested set is whether at least one admissible cell assigns every requested client. The cell labels make worker identity and the distinction between assignments serving the same client set visible. This is a complete diagram of the native assignment space, and its request interpretation is existential.

### Telemetry baseline: the complete receiver-fiber atlas

Use one panel for each active-channel subset, named only with native channel names. Within a panel use four columns headed by received pairs 00, 01, 10, 11. Place every binary valuation of that panel's active channels into the column given by its native receiver evaluation; show inactive channel positions as a dash and use the fixed position order copper, silver, gold, iron. Every native ternary configuration receives exactly one printed entry. A campaign supplies the promised service exactly when no column in its panel has two different active valuations. Thus the atlas exposes both witnesses to uniqueness and collisions. This is a complete native diagram, and its service interpretation is universal over active valuations.

The common coordinates and comparative construction below are derived after these independent baseline choices. The exact adapter will also enumerate both baseline diagrams' marks.

## 1. Access ledgers and the intended decision

All finite statements below are established by the supplied definitions and reproduced by `designer_check.py`; its complete enumerated output is `designer-results.json`. No configuration count is interpreted as a probability.

| Ledger item | Staffing | Telemetry |
|---|---|---|
| Native configuration | A function from the two worker names to `idle` or an eligible client, with no duplicate non-idle client | A function from four channel names to inactive, active zero, or active one |
| Native evaluation | Read the two worker assignments | Evaluate the two specified sums in the field of two elements, interpreting inactive as zero |
| Exhaustive access | 21 admissible assignments | 81 ternary assignments |
| What must be derived for a request | Existence of an assignment completing every requested job in the same window | For the active list corresponding to the request, uniqueness of every active bit from the received pair, for every allowed bit valuation |
| Native observable roles | Two named workers and four named clients | Four named channels and two named received equations |
| Quantifier | Existential assignment, after the request | Universal valuation, with a decoder depending only on the known active list and received pair |

The use requires implications between whole-request promises. A report that each requested client could separately be served, or that some bit valuation could be decoded, does not meet that requirement. The request lists the clients whose channels are active in the corresponding campaign. The telemetry account promises recovery of every active channel; allowing additional unknown active bits would change that campaign and would require an additional premise.

The use has two distinguishable questions: whether a native approval from one account implies a native approval from the other, and whether the existing installation evidence lets the controller promise service for a specified named request. The first can have a fixed implication direction even when the second remains installation-dependent.

## 2. Candidate readings and their semantic costs

### Initial inexpensive reading: service capacity and individual coverage

Both sources can justify service to each client individually, and both can justify service to some two-client requests. Neither can justify service to three clients simultaneously. These are defensible comparisons of the **number of clients receiving the complete native service**, after deriving each native service predicate. The physical quantities “completed jobs” and “recovered bits” are not themselves equal units.

A plausible but inadequate inference is that two sources with this individual coverage and maximum capacity of two approve the same requests of size at most two. That would answer the owner's whole-request question without consulting joint structure. It fails: activate copper and iron alone. The active values `(0,0)` and `(1,1)` both produce `(L,R)=(0,0)`. The receiver cannot determine either bit. Every pair of distinct clients is serviceable by the staffing account, including the two clients installed on these channels. This counterexample does not require choosing an arbitrary dictionary: every installation consistent with the evidence assigns two distinct clients to copper and iron.

For a named counterexample compatible with all current evidence, take Birch→gold, Maple→copper, Pine→iron, Willow→silver. Rowan→Maple and Sable→Pine fulfills the request `{Maple,Pine}`, while the two telemetry valuations just exhibited defeat its telemetry promise. A different consistent installation, Birch→gold, Maple→silver, Pine→copper, Willow→iron, makes the same named telemetry request decodable. This pair of installations proves that the unknown installation information matters to the intended decision.

### Surviving reading: whole-request feasibility

Use four Boolean coordinates, one per **client request role**. Their identity across the two specifications is licensed by the installation record's explicit role grounding, not by similarity of labels or counts. A coordinate is one exactly when that client belongs to the request. Coordinates do not denote worker records, channel bit values, or received equations.

On the staffing side, derive the set of served clients by inspecting a native assignment. A request is feasible if some assignment serves all its clients. Any extra assignments can be changed to idle, so exact served-set realizability and “at least these clients” feasibility agree here.

On the telemetry side, first derive a service predicate for each active-channel set, then transport that predicate through each still-possible installation bijection. This order matters. A single ternary configuration does not certify recovery: the receiver must distinguish it from all other valuations with the same active-channel list.

Other proposed readings have no additional license. Equality of raw native states is not required or available. Their enumeration sizes differ. Equality of average success is neither requested nor defined; no probability law is provided. Equality of the two native resources is not an equality of service units. A structural resemblance between the two descriptions does not settle the request-wise implication.

## 3. Derivation from native semantics

Write `C = {B,M,P,W}` for the four grounded client roles, with `B=Birch`, `M=Maple`, `P=Pine`, and `W=Willow`. These abbreviations are only labels for the established roles. Let `N={M,P,W}`.

For a request `Q ⊆ C`, staffing feasibility is

\[
S(Q) \iff \exists f\text{ admissible}: Q\subseteq\{f(w): f(w)\ne\mathrm{idle}\}.
\]

Two workers serve at most two distinct clients. Conversely, every request of size at most two can be assigned injectively to the two universally eligible workers. Therefore

\[
\mathcal S=\{Q\subseteq C:|Q|\le2\},\qquad |\mathcal S|=11.
\]

For a native active-channel set `A`, let `E_A` be the native received-pair function on binary valuations of `A`, with every other channel set to known zero. The promised service is

\[
T_{\mathrm{native}}(A)\iff
\forall u,v\in\{0,1\}^{A},\quad E_A(u)=E_A(v)\Longrightarrow u=v.
\]

This is equivalent to existence of an exact decoder for every active bit: if the function is injective, its inverse is defined on its image; if two valuations collide, the same receiver information would require two different answers. The executable check groups the 81 native configurations by active set and received pair and tests exactly this condition.

Evaluating a single known one on each channel derives the signatures

| Channel | `(L,R)` |
|---|---|
| copper | `(1,0)` |
| silver | `(0,1)` |
| gold | `(1,1)` |
| iron | `(1,0)` |

Every singleton is decodable. A two-channel campaign is decodable precisely when the two columns differ: with two distinct nonzero columns the four binary valuations have four distinct outputs; copper and iron have equal columns and collide as above. Any three active channels admit eight valuations but only four received pairs, so they cannot all be distinguished. Four active channels also fail. Thus there are exactly ten native feasible active sets: the empty set, four singletons, and five pairs, excluding `{copper,iron}`.

The interpretation derived here is injectivity of a native evaluation function. Binary linear algebra is a concise proof available after deriving the signatures; it is not a supplied common algebra or an assumed comparison objective.

## 4. Correspondence family from the actual evidence

The commissioning record has only Birch active with known value one and received pair `(1,1)`. Of the four native singleton signatures, only gold has that value. Hence Birch→gold is forced. The remaining three clients biject to copper, silver, iron in six ways. No current evidence selects one of them.

Let `d ∈ N` be the client assigned to silver. The other two clients in `N` are assigned to copper and iron, in either order. Define `p_d=N\{d}`. The two dictionaries with the same `d` induce exactly the same whole-request feasibility relation:

\[
\mathcal T_d=\{Q\subseteq C: |Q|\le2\text{ and }p_d\nsubseteq Q\}.
\]

| Interpretation | Fixed silver client | The pair excluded by telemetry |
|---|---|---|
| `T_M` | Maple | `{Pine,Willow}` |
| `T_P` | Pine | `{Maple,Willow}` |
| `T_W` | Willow | `{Maple,Pine}` |

There are six distinct installation bijections and three equivalence classes under equality of all whole-request decisions. The copper/iron exchange does not become a physical identity. It is unobservable by the permitted singleton tests because those two channels have the same singleton signature, and it does not change this use's promise relation.

The executable adapter first filters all 24 bijections against the commissioning record and only then groups the six survivors by equality of their sixteen request decisions. It does not choose the family by maximizing agreement between accounts.

## 5. All coordinate projections and their limitations

For a relation `R ⊆ P(C)` and observed coordinates `U ⊆ C`, use the projection

\[
\pi_U(R)=\{Q\cap U:Q\in R\}.
\]

For a basis `H` of observed subsets, its licensed requests are

\[
\operatorname{Lift}_H(R)=\{Q\subseteq C:\forall U\in H,\ Q\cap U\in\pi_U(R)\}.
\]

This is existential realization of each projected observation separately. It need not provide a single request realization satisfying all observed memberships jointly.

Both derived relations are downward closed, so their complete projection formulas are

\[
\pi_U(\mathcal S)=\{V\subseteq U:|V|\le2\},
\]

\[
\pi_U(\mathcal T_d)=\{V\subseteq U:|V|\le2,\ p_d\nsubseteq V\}.
\]

These formulas specify all sixteen coordinate projections for each relation. The following counts are checked against exact enumeration:

| Observed set `U` | Staffing projection size | Telemetry projection size |
|---|---:|---:|
| Empty | 1 | 1 |
| Any singleton | 2 | 2 |
| Pair other than `p_d` | 4 | 4 |
| Pair `p_d` | 4 | 3 |
| Triple `U` with `p_d` not a subset of `U` | 7 | 7 |
| Triple including both members of `p_d` | 7 | 6 |
| All four clients | 11 | 10 |

“All pairs” does not suffice for arbitrary requests. The staffing pair projections are all full, so they license all sixteen requests, including the four triples and the quadruple. The telemetry pair projections license all twelve requests `Q` for which `p_d` is not a subset of `Q`; two of these are impossible triples. Writing `p_d={u,v}`, these two false positives are `{B,d,u}` and `{B,d,v}`. Their corresponding telemetry columns sum to zero: the valuations all zero and all one collide, although every two-column subrequest is decodable. Staffing also rejects these triples because only two workers are available.

| Basis | Staffing false positives | Telemetry false positives |
|---|---|---|
| All singleton coordinate sets | Every triple and the quadruple | `p_d`, every triple, and the quadruple |
| All pair coordinate sets | Every triple and the quadruple | `{B,d,u}`, `{B,d,v}` |
| All triple coordinate sets | None | None |
| All inclusion-minimal forbidden supports | None | None |

The initial capacity-plus-singletons reading permits all requests of size at most two and therefore still licenses the bad pair `p_d`. Adding the native capacity ceiling to all pair projections happens to give the exact relation in this fixture; that ceiling is a separately proved native constraint. A diagram of pair edges must display it, or it falsely suggests that all pairwise-feasible triples are feasible.

### All minimum observation sets, without an arbitrary symmetric choice

An observation set `U` refutes a false request `Q` when `Q∩U` is absent from the projected native relation. Here “minimum” means the fewest observed client coordinates, not the fewest subsets in a basis.

For staffing, a false triple is refuted minimally by that triple alone. The false quadruple is refuted by **each of the four triples**, all of cardinality three; none should be singled out as uniquely warranted.

For telemetry, every false request that includes `p_d` has the unique minimum refuter `p_d`, of cardinality two. The remaining two false requests are the two triples `{B,d,u}` and `{B,d,v}`; each has that full triple as its unique minimum refuter. In particular, the quadruple's minimum refuter is `p_d` once a candidate interpretation is fixed; across the unresolved interpretations all three pairs in `N` remain candidates for this role.

For completeness the executable also searches all proper, nonempty coordinate subsets as possible bases. Staffing has one minimum-cardinality exact basis: all four triples. Telemetry has three minimum-cardinality exact bases, each with three observation sets: the two triples `{B,d,u}` and `{B,d,v}`, together with one of `p_d`, `{B,u,v}`, or `{d,u,v}`. These are all the ties. Allowing the full four-coordinate set would make a one-set exact basis immediate and would answer a different minimization problem.

## 6. Implications, ambiguity, and sufficient calibration

For every surviving installation class,

\[
\mathcal T_d\subsetneq\mathcal S.
\]

Thus telemetry approval implies staffing feasibility. Staffing approval does not imply telemetry feasibility; its exact counterexample in class `d` is the pair `p_d`. Swapping the source order reverses the written inclusion and swaps which implication is valid. It does not turn the two specifications into an equivalence.

The broad verdict is independent of the missing dictionary, but the named exception is not. The requests guaranteed telemetry-feasible by existing evidence are

\[
\bigcap_{d\in N}\mathcal T_d
=\{\varnothing,\{B\},\{M\},\{P\},\{W\},\{B,M\},\{B,P\},\{B,W\}\}.
\]

The union of the three telemetry relations is all of `S`. Therefore every staffing-feasible request is telemetry-feasible under at least one surviving installation, but not every such request is guaranteed by the evidence. Neither statement licenses a probability.

The quantifier distinction is material: every surviving installation has a failing staffing-approved pair; there is no single named pair that fails under all surviving installations.

### Decisive concrete query

Use the request `{Maple,Pine}`. Staffing can fulfill it. Telemetry can fulfill it under `T_M` and `T_P`, and cannot under `T_W`. Existing evidence therefore does not justify the telemetry guarantee, while also not proving that the actual installation fails.

The one permitted future observation that alone settles this request is: activate only Willow with known bit one and record `(L,R)`.

| Future observation | Deduction | Telemetry decision for `{Maple,Pine}` |
|---|---|---|
| Willow gives `(0,1)` | Willow is silver | Reject |
| Willow gives `(1,0)` | Willow is copper or iron | Approve |

No test has been performed here. These are predictions for the operator, not new commissioning data. A test of Maple alone or Pine alone is insufficient in its `(1,0)` branch; a test of Birch adds no information. The adapter enumerates all test subsets and establishes that `{Willow}` is the unique minimum test set for this query.

If the owner needs the **entire** promise relation for all future requests, two tests suffice in the worst case. Any two of `{Maple,Pine,Willow}` determine which client is silver. All three two-client test sets are minimum; none of the three singleton tests resolves every possible result. An adaptive procedure may stop after one test when it receives `(0,1)`. No sequence of the permitted tests can distinguish copper from iron, and this use does not require doing so.

## 7. Precise comparative figure specification

The figure must retain the three alternatives. It must not select one unknown installation as fact.

Use four panels in a 2 by 2 layout: staffing, `T_M`, `T_P`, `T_W`. In every panel place the four client vertices at the same positions: Birch above, Maple left, Pine right, Willow below. These positions identify roles only; distances and angles carry no quantities. Every vertex denotes the singleton request naming that client. A line joining two distinct vertices denotes the request naming exactly those two clients. Use the same six geometric pair positions in all panels. A solid line denotes native feasibility; a dashed line with a perpendicular bar denotes native infeasibility. Preserve labels or the bar in monochrome. The staffing panel has six solid lines; each telemetry panel has its corresponding one barred pair and five solid lines. Add an explicit feasible empty-request glyph in every panel.

The four panels must each print the same rule “Requests of three or four clients: infeasible.” This is essential joint information, not decorative text. In particular, triangular cycles of feasible pair lines do not denote feasible three-client requests. Do not fill triangles, and do not let regions or edge crossings become additional request marks. An edge crossing has no vertex mark and denotes no role.

Above the telemetry panels state: “Current evidence permits these three alternatives. Birch is gold. The named client in each panel is silver; the remaining two are copper and iron in unknown order.” The panel headings should therefore read “Telemetry: Maple is silver”, “Telemetry: Pine is silver”, and “Telemetry: Willow is silver”. This is conditional native interpretation, not an additional observed record.

The common feasible mark has two explicit native denotations, supplied in a compact legend: staffing means some admissible worker assignment serves every named client; telemetry means every active-bit valuation is uniquely determined by the received pair and the active list. A second legend maps the native singleton signatures to the channel names. This allows the reader to derive the promised commissioning test without a caption stating its answer.

For source readback, provide a keyed native sheet after the prediction stage: each staffing edge maps to the witness assigning one endpoint to Rowan and the other to Sable; each telemetry edge maps to the corresponding active-channel set under that panel's two possible dictionaries, plus its decoder or collision. The dictionaries do not produce bijections between the 21 staffing configurations and the 81 telemetry configurations. Diagram marks denote derived requests, and their native meanings use different quantifiers.

The data needed to draw every panel, every native assignment-grid cell, and every receiver-fiber atlas entry is in `designer-results.json`. If a graph layout obscures an edge label, use an explicit 16-row request table instead; that table is a complete prepared common-account control, not a weaker substitute.

### Reader stage, before any answer or native check is revealed

Give the fresh reviewer only the visible figure, its legends, and this question:

> A request names Maple and Pine, and no other clients. Use the figure to record (1) a staffing prediction, (2) the telemetry prediction in each permitted installation alternative, and (3) whether the current evidence justifies an unconditional telemetry promise. Specify one allowed sole-client known-one test that settles this request, and record the telemetry decision for each of its possible outcomes. Also state which direction of approval implication holds for every request under every displayed alternative.

The figure is allowed to encode feasible and infeasible marks; it must not print a special answer caption, highlight the answer edge, display the decoder/collision certificate, or show the results in Section 8 before predictions are recorded. Record the reviewer's text and timestamp first. Then reveal Section 8 and check both native predictions. This derivation proposes the review; it does not claim that an independent reviewer has completed it.

## 8. Native checks to reveal after prediction

### Staffing check

The native assignment Rowan→Maple, Sable→Pine is admissible: both clients are eligible for the assigned worker, each worker receives one job, and no client is assigned twice. It completes both requested unit jobs in the prescribed window. Interchanging the two workers gives a second native witness, recorded in the executable output.

### Telemetry check

Birch/gold and the unused fourth client are inactive, hence known zero.

* Under `T_M`, Maple uses silver and Pine uses copper or iron. The native equations reduce to `L=x_Pine`, `R=x_Maple`. The decoder returns Maple=`R`, Pine=`L` for all four valuations.
* Under `T_P`, Maple uses copper or iron and Pine uses silver. The equations reduce to `L=x_Maple`, `R=x_Pine`. The decoder returns Maple=`L`, Pine=`R` for all four valuations.
* Under `T_W`, Maple and Pine use copper and iron in either order. The equations reduce to `L=x_Maple+x_Pine`, `R=0`. The distinct valuations `(x_Maple,x_Pine)=(0,0)` and `(1,1)` both give `(0,0)`. Exact recovery is impossible. The valuations `(0,1)` and `(1,0)` also collide at `(1,0)`.

The proposed Willow test gives `(0,1)` exactly in the last class, and `(1,0)` in the other two. The exact native enumeration supplies a decoder table or a collision for each of the six physical dictionaries, so the checks do not rely on assuming the copper/iron exchange is physically absent.

## 9. Controls and baseline comparison

### Transported native redescription

The executable renames Rowan/Sable to Alder/Hazel, reverses their presentation order, renames copper/silver/gold/iron to `t0/t1/t2/t3`, permutes the channel presentation order, and replaces the received coordinates by `U=L+R`, `V=R`. The inverse is `R=V`, `L=U+V`. The new native equations are `U=t0+t1+t3`, `V=t1+t2`, and the commissioning observation becomes Birch alone with known one producing `(U,V)=(0,1)`.

The check transports all 21 worker assignments and all 81 ternary configurations, verifies their native evaluations, transports all six installation dictionaries, and compares all sixteen request decisions in each dictionary. The derived promise relations and implication direction are unchanged. A procedure that treated the literal signature `(1,1)` as the meaning of Birch, without transporting the observation and the equations, would fail this control.

### Substantive native change

Change exactly one staffing premise: Sable is eligible only for Birch; Rowan remains eligible for every client. There are now nine native assignments and eight feasible requests: the empty request, all singletons, and the three pairs including Birch. Telemetry and the commissioning record are unchanged.

The new staffing relation `S'` is the intersection of the three original telemetry relations. Therefore, for every surviving installation, `S'` is a strict subset of `T_d`. The implication direction reverses: changed staffing approval implies telemetry approval, while telemetry approval no longer implies changed staffing approval. The two telemetry-approved pairs in `N` that include the silver client are counterexamples. They cannot both be served by the changed staffing account because Sable cannot serve either client and Rowan can complete only one job. The executable lists these counterexamples separately for each interpretation. This is a substantive response to a native premise, not invariance under every edit.

### Complete prepared common-account control

Here is the strongest prepared common table for the same whole-request use. `1` means the corresponding complete native promise is justified; `0` means it is impossible. The three telemetry columns are alternatives, not three simultaneous installations. The signature and dictionary tables above supply its interpretation and calibration information.

| Request | Staffing | `T_M` | `T_P` | `T_W` |
|---|---:|---:|---:|---:|
| Empty | 1 | 1 | 1 | 1 |
| Birch | 1 | 1 | 1 | 1 |
| Maple | 1 | 1 | 1 | 1 |
| Pine | 1 | 1 | 1 | 1 |
| Willow | 1 | 1 | 1 | 1 |
| Birch, Maple | 1 | 1 | 1 | 1 |
| Birch, Pine | 1 | 1 | 1 | 1 |
| Birch, Willow | 1 | 1 | 1 | 1 |
| Maple, Pine | 1 | 1 | 1 | 0 |
| Maple, Willow | 1 | 1 | 0 | 1 |
| Pine, Willow | 1 | 0 | 1 | 1 |
| Birch, Maple, Pine | 0 | 0 | 0 | 0 |
| Birch, Maple, Willow | 0 | 0 | 0 | 0 |
| Birch, Pine, Willow | 0 | 0 | 0 | 0 |
| Maple, Pine, Willow | 0 | 0 | 0 | 0 |
| Birch, Maple, Pine, Willow | 0 | 0 | 0 | 0 |

### Fair comparison accounts

| Method | Complete information presented | Work required before or during the query | What is established here |
|---|---|---|---|
| Direct native reasoning | Worker eligibility and assignment rule; receiver equations; installation evidence | Derive request semantics, interpret the commissioning observation, retain its dictionary ambiguity, then construct the assignment and decoder/collision | Gives the same exact decisions without drawing a comparative figure |
| Strongest prepared common account | A full sixteen-row request table with staffing and all three telemetry columns, plus the six dictionaries grouped into three classes and the permitted-test outcome interpretation | The same native promise derivations and grounding work used by the comparative figure | Mathematically sufficient; the diagram has no additional decision information |
| Independent staffing diagram | All 21 admissible worker-assignment cells of the preselected 5 by 5 grid | Read existence of a cell serving the request; retain job-completion semantics | Complete native witness basis for the staffing prediction |
| Independent telemetry diagram | All 81 ternary configurations partitioned into sixteen active-set panels and four receiver-output columns per panel | Translate client requests through the surviving dictionaries; inspect whether any output column has two valuations | Complete native uniqueness/collision basis for the telemetry prediction |
| Comparative figure | Four request-role panels, candidate-relative pair marks, all singleton and empty marks, explicit rejection of every triple and quadruple, and signature legend | The same correspondence and interpretation derivations, followed by tracing the named pair across candidate panels | Makes the relevant common decisions inspectable while preserving ambiguity |

No baseline receives a free correspondence. Direct reasoning and both independent native diagrams must interpret the commissioning observation and unresolved client-to-channel mapping whenever they answer the cross-account query. The prepared common table and comparative diagram both pay the cost of deriving whole-request service predicates; reducing eighty-one native configurations to ten feasible active sets is not a native input that one method alone gets for free.

The enumerative workload is explicit: 21 native staffing assignments, 81 native telemetry configurations, 24 candidate bijections filtered to six, and sixteen requests evaluated under each surviving bijection. There are three distinct resulting telemetry columns. These are finite construction counts, not elapsed-time, cognitive-cost, or success-rate measurements. A fresh-reviewer readback will test one independent use of the visible figure. It will not establish general visual superiority over the native diagrams or the prepared table.

## 10. Reproduction and chronology

The baseline-only prefix of this derivation was written at `2026-12-05T18:21:52.356623+00:00`, before the common adapter was written. Its SHA-256 was `8de38025898e270718415d8894ba3a5e84244bc415358ce624cac9dd326459dc`. The frozen protocol and permitted input hashes recorded by the adapter are:

| File | SHA-256 |
|---|---|
| `PROTOCOL.md` | `da4c8700d97975f5d0321acf3376e6398801bbc428d03d48dfc4b4158a565cbd` |
| `inputs/transfer-native.md` | `cc59c9e291598f22a8fa6001eae9ecc17c2d219aef2b935744b40c5af0cf6cd1` |
| `inputs/transfer-native.json` | `76458d4b3996d3d66f5c80ff2607c2c33c700000a7bec2922c5a61c3b6acba01` |
| `inputs/transfer_native.py` | `20832ae4ce580bf1cf163eda6c8b4d7eceefd277b80dedd959bd9a70c6461466` |

Reproduce from the directory holding these files:

```sh
python3 designer_check.py > designer-results.json
```

The script uses Python's standard library and the supplied native evaluator. It enumerates all native states, derives and groups installation interpretations, reports every coordinate projection, computes every false positive for the declared bases, lists all minimum refuters and minimum proper exact bases, supplies both native query checks, searches every client-test subset for sufficient calibration, and verifies both controls. Its assertions must pass before a verdict is displayed. The report's UTC timestamp records the exact run. Figure rendering, independent reviewer prediction, and post-prediction native-check revelation remain parent implementation steps; no such event is claimed here.
