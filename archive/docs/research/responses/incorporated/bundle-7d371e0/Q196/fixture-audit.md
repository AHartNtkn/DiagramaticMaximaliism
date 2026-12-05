# Fixture-author audit after the independent application

## Result and scope

The independent application passes the finite mathematical checks. The staffing and telemetry specifications support different quantified service guarantees. Their comparison by client-request admission is justified by the supplied intended use; it does not identify worker assignments with bit assignments, equate their services, or provide an installation-independent decoder for client-labelled values.

The runnable independent audit is `fixture_audit_check.py`; its saved result is `fixture-audit-check.json`. Run it from any working directory with:

```bash
python3 /workspace/scratch/a95e3a561e81/q196r2/fixture_audit_check.py
```

It reads the frozen native JSON and saved derivations. It imports no native evaluator, applying-designer adapter, parent producer, or generic comparison implementation. It directly enumerates the native specifications and checks all 21 staffing assignments, all 81 telemetry configurations, all 16 requests, all six grounded installation dictionaries, every saved projection, every minimum proper projection basis, the minimum calibration sets, both complete native baseline datasets, and the two distinct substantive controls. Its result is `passed: true`.

## Provenance and order of disclosure

This is an artificial design case created within this session. Its service specifications and commissioning record are stipulated exact inputs. They are not reports of a physical installation or measurements performed in this session.

1. The parent froze `PROTOCOL.md` and supplied its hash to the fixture author before requesting the native inputs.
2. The fixture author wrote the two native accounts, their independent exact evaluator, the intended admission use, and the permitted installation evidence. The input files supplied no common feature table, comparison-kind field, derived dictionary, selected query, figure, or anticipated verdict.
3. The fixture author sent paths, hashes, and scope checks. The anticipated mathematical result remained undisclosed to the parent and applying designer during the application.
4. The parent assigned a fresh applying designer without inherited conversation turns. The designer received the protocol and native inputs. The designer recorded the two complete native baseline constructors before the cross-account derivation. The saved baseline lock reports `2026-12-05T18:21:52.356623+00:00` and initial derivation SHA256 `8de38025898e270718415d8894ba3a5e84244bc415358ce624cac9dd326459dc`.
5. The applying designer completed its derivation and executable results. The result file records `2026-12-05T18:29:21.484346+00:00`.
6. The parent then authorized the fixture author to read those outputs and disclose the anticipated result. This audit was written after that disclosure boundary.

This order is documented by the session messages and the saved baseline lock. Hashes identify frozen bytes; a hash alone does not prove chronology. The fixture author's anticipated solution was not independently timestamped as a sealed prediction. Its retrospective disclosure therefore supplies an audit, not a second preregistered prediction. The fresh applying designer and reviewer are separate agent contexts, not independent human participants. The case establishes a completed within-session application under those conditions.

The finite scope check passes: staffing has 21 configurations and six native roles (two workers and four clients); telemetry has 81 configurations and six native roles (four channels and two received bits). Neither account supplies a privileged time order. The native services do not require a known normalization map.

## Previously withheld anticipated result

Let the client set be

\[
C=\{\mathrm{Birch},\mathrm{Maple},\mathrm{Pine},\mathrm{Willow}\}.
\]

The intended use asks which requested client sets can receive each specification's complete service. Equal individual coverage and equal maximum admitted cardinality are plausible first comparisons, but they cannot answer that use: those facts agree while some two-client requests differ. The comparison must retain joint request feasibility.

For staffing, every worker can serve any one client or remain idle, and two workers cannot both serve the same client. The admissible assignment count is \(5^2-4=21\). A request is licensed precisely when

\[
\operatorname{Staff}(Q)
\iff
\exists a\in\operatorname{Assignments}: Q\subseteq\operatorname{served}(a)
\iff |Q|\le2.
\]

Thus its feasible request family \(\mathcal S\) has \(1+4+6=11\) members. The existential assignment is native evidence, not an assertion that every assignment serves the request.

For telemetry, fix the active channel set \(A\), which the receiver knows. Let \(E_A\) evaluate the two supplied equations on active bit valuations. Its native promise is

\[
\operatorname{Recover}(A)
\iff
\exists d_A:\mathbb F_2^2\to\mathbb F_2^A\;
\forall x\in\mathbb F_2^A:\ d_A(E_A(x))=x.
\]

This is equivalent to injectivity of \(E_A\). An injective map has an inverse on its image, extended arbitrarily to unattained outputs. Conversely, if two distinct valuations give the same output, no decoder can return both valuations from that output. This is a universal guarantee over active messages, distinct from the staffing existential guarantee.

Evaluation on a sole active bit equal to one yields:

| Native channel | Received pair \((L,R)\) |
|---|---|
| copper | \((1,0)\) |
| silver | \((0,1)\) |
| gold | \((1,1)\) |
| iron | \((1,0)\) |

Every singleton succeeds. Exactly one channel pair fails: copper and iron. Their active valuations `00` and `11` both produce \((0,0)\), while `01` and `10` both produce \((1,0)\). The other five pairs give four distinct outputs. Every set of three or four channels fails because at least eight possible valuations must map to four outputs. Telemetry therefore admits ten native active sets.

The supplied Birch calibration fixes Birch to gold. It leaves six bijections for the other three clients. Let

\[
N=\{\mathrm{Maple},\mathrm{Pine},\mathrm{Willow}\},\qquad d\in N
\]

name the client assigned to silver. The other two clients form the forbidden pair \(p_d=N\setminus\{d\}\). The client-request family under that installation class is

\[
\mathcal T_d=\{Q\subseteq C:|Q|\le2\ \land\ p_d\nsubseteq Q\}.
\]

Each class denotes two distinct physical dictionaries, differing in the assignment of copper and iron. Both dictionaries induce the same request decisions. All six dictionaries remain possible; quotienting them by equality of request decisions does not establish identity of installations.

| Silver client | The one staffing-feasible pair telemetry rejects |
|---|---|
| Maple | Pine and Willow |
| Pine | Maple and Willow |
| Willow | Maple and Pine |

For all three classes,

\[
\mathcal T_d\subsetneq\mathcal S.
\]

Consequently, telemetry approval entails staffing approval under every grounded interpretation. The converse fails under every interpretation, but the evidence does not select one named pair that fails under all interpretations. The intersection of the three telemetry families has eight requests: the empty request, four singletons, and the three Birch pairs. Their union equals all eleven staffing requests. These are exact finite counts, not probabilities.

This joint-feasibility discrepancy and its interpretation-dependent location were the fixture author's anticipated core result. The applying designer independently selected the same consequential kind of comparison and retained the residual alternatives.

## The designer's selected query and the necessary observation

For the query \(Q=\{\mathrm{Maple},\mathrm{Pine}\}\), staffing succeeds. Telemetry succeeds if Maple or Pine is silver and fails if Willow is silver. The current grounding therefore supports neither an unconditional telemetry approval for that pair nor a claim that the actual installation rejects it.

The uniquely sufficient single-client experiment within the permitted observation family is to activate Willow alone with known bit one:

| Proposed observation | Consequence for the query |
|---|---|
| Willow returns \((0,1)\) | Willow is silver; reject Maple and Pine together. |
| Willow returns \((1,0)\) | Willow is copper or iron; approve Maple and Pine together. |

These are predicted branches of a proposed observation. Neither result was obtained from a physical experiment in this session. A Maple-only or Pine-only observation leaves its \((1,0)\) branch split between opposite query decisions. Birch repeats existing information. Hence zero tests cannot decide the query and Willow alone is the unique minimum one-test choice.

To determine the entire admission family, every pair of distinct non-Birch tests is a minimum sufficient fixed test set. Two tests are necessary in the worst case; an adaptive procedure can stop after its first \((0,1)\) result. No permitted observation distinguishes copper from iron. Complete physical dictionary recovery remains impossible under this observation family and is unnecessary for admission.

**Decoder scope must remain explicit.** The inferred relation concerns native channel-bit recovery with the active channel list known to the receiver. It does not establish a single client-labelled decoder that works without installation knowledge. After Willow returns \((1,0)\), both successful admission classes remain. If Maple is silver, its value is read from \(R\); if Pine is silver, Pine's value is read from \(R\). The admission decision is fixed, while the client labels of decoded values can remain unresolved. A claim about a uniform client-labelled decoder would require another question and additional grounding.

## Projection and basis audit

The implementation's exact projection checks agree with direct enumeration:

- For staffing, singleton and pair projections license all sixteen requests. Their false positives are the four triples and the four-client request. All four triple projections form the unique minimum exact basis drawn from proper nonempty client subsets.
- For a telemetry class, singleton projections also license all sixteen requests. Pair projections reject requests including its forbidden pair, but still license the two infeasible triples containing Birch, the silver client, and one of the other clients. A figure showing only pair feasibility must therefore state the independent prohibition on all triples and the four-client request.
- Write the forbidden pair as \(\{u,v\}\) and the silver client as \(d\). A minimum proper telemetry basis consists of the two triples \(\{\mathrm{Birch},d,u\}\), \(\{\mathrm{Birch},d,v\}\), together with one of \(\{u,v\}\), \(\{\mathrm{Birch},u,v\}\), or \(\{d,u,v\}\). There are three tied minimum bases. The independent audit exhaustively checks those ties and all minimum refuters.

The minimization explicitly excludes the full four-client projection. Including it would permit a trivial one-element exact basis. Neither claim should be generalized to a different allowed family of observations.

## Native baseline and control audit

The designer fixed two complete native constructors before deriving cross-account request policies. The parent has rendered both:

- `figures/native-staffing-grid.svg` and `.png` show every worker-choice pair, marking 21 admissible assignments and four forbidden duplicate-client pairs. Different assignments remain distinct even when they serve the same client set.
- `figures/native-telemetry-atlas.svg` and `.png` show all 81 ternary channel words in sixteen active-set panels and four received-output columns per panel. Multiplicity is explicit, so exact recovery or a collision can be read from each native panel. The additional channel-column compression is derived solely from native equations and uses no client installation dictionary.

The audit checks the complete data for both diagrams against independent native enumeration. Visual inspection of both PNG exports confirms the specified complete grids, native labels, decoding instructions, and collision markings are present. These are substantive native baselines, not sparse pictures selected to make comparison fail.

A prepared table listing all sixteen requests against staffing and all three telemetry alternatives carries the same decision information as the comparative diagram. The diagram's contribution is the organized presentation of derived joint constraints and remaining interpretations. This case does not establish superiority to a correct exhaustive table or a measured speed or accuracy advantage over the complete native diagrams.

The substantive controls must remain separate:

| Changed native premise | Staffing assignments | Feasible requests | Relation to each original telemetry policy |
|---|---:|---:|---|
| Designer: Sable may serve only Birch or remain idle | 9 | 8 | Strict subset; equals the intersection of the three telemetry policies |
| Parent: Sable is unavailable and must remain idle | 5 | 5 | Strict subset |

Both changes reverse the base case's implication: staffing approval now entails telemetry approval, and telemetry approval need not entail staffing approval. They are different cases with different native counts. The first retains maximum request cardinality two, so the changed relation cannot be explained by a change in maximum cardinality alone.

For redescription, role renaming and ordering changes must transport the dictionaries and calibration records. The invertible received-coordinate change \((U,V)=(L+R,R)\) preserves injectivity and all admission decisions when transported consistently. It changes Birch's displayed calibration from \((1,1)\) to \((0,1)\); literal coordinate values are not invariant. The saved designer and parent redescription derivations use this transport. The audit does not infer identity of native configurations from equality of their projected request decisions.

## File identities at audit time

The four frozen files still match the values reported before the independent application. The remaining hashes identify the exact derivations inspected for this audit; they do not assert that future regenerated files must retain timestamp-dependent bytes.

```text
da4c8700d97975f5d0321acf3376e6398801bbc428d03d48dfc4b4158a565cbd  PROTOCOL.md
cc59c9e291598f22a8fa6001eae9ecc17c2d219aef2b935744b40c5af0cf6cd1  inputs/transfer-native.md
76458d4b3996d3d66f5c80ff2607c2c33c700000a7bec2922c5a61c3b6acba01  inputs/transfer-native.json
20832ae4ce580bf1cf163eda6c8b4d7eceefd277b80dedd959bd9a70c6461466  inputs/transfer_native.py
b3ef7fc70b6c40e3d730e210faaa5e24b52d48513fe7a0bdbdf8cf7f9b0aad00  designer-derivation.md
5fbf65ed6e4b80346629f8314d51aad5db60f0866671105df6b61298a5155ad1  designer_check.py
026640a76353669b71eaa1f5c22585532c00ec5c20029235cbef1f62036068ce  designer-results.json
4542eae6d2172caa46346f51e4c5807ddfc7b8fe84754772b2976941580169ae  derive.py
61d2bfaa9a65c21fbeba3584afdeff6c0776380b4ce13edd70bdd6deb20887d9  results/transfer.json
b384f27383cb2206e055a8cd30b0150cdc484bd70297a9e724954ae497af217c  fixture_audit_check.py
317f6cb11e7cce374e4b5f150859b42d64e311eb76b5466209c8a74efb169143  fixture-audit-check.json
```

No error was found in the checked finite results. The remaining qualifications are limits of what this test establishes: synthetic within-session transfer, grounded admission under the native receiver-information premise, optimal observation counts within the supplied calibration family, and no measured general cognitive advantage. They are not unresolved arithmetic or logical obligations in this fixture.
