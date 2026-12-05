# Independent reviewer: native readback

Recorded at: 2026-12-05 18:39:51 UTC

## Outcome and chronology

All five recorded admission predictions agree with the native specifications. No admission decision needs correction. One scope clarification is necessary: the promised recovery is labelled by native channel, with the active-channel list known to the receiver; settling admission does not reconstruct the missing client-to-channel dictionary.

The figure question was answered before source checks. The immutable prediction was saved at 2026-12-05 18:37:25 UTC, after inspecting only the actual `figures/transfer.png` image and `reviewer-question.md`. Its recorded SHA256 is `b41a1a79ec0eeeb068bb50750234a68c4e3d9e320ba69d246fcc93c49e98c90f`. Only after the separate follow-up authorization did I read `native-readback.md` and `inputs/transfer-native.md`. I did not inspect other project results, source implementations, `derive.py`, or `checker.py`. The original prediction has not been edited.

This is a model readback test, not a human study. The specifications and Birch observation are stipulated inputs. No future Willow observation was obtained during this review.

## Comparison against every recorded prediction

| Recorded prediction | Native verification | Outcome |
| --- | --- | --- |
| Staffing approves Maple–Pine. | Assign Rowan to Maple and Sable to Pine. Both assignments are eligible, and neither worker receives more than one job. | Confirmed. |
| Maple-silver telemetry approves Maple–Pine. | Restricting the equations to these two active channels gives L=p and R=m; hence m=R and p=L. | Confirmed. |
| Pine-silver telemetry approves Maple–Pine. | Restriction gives L=m and R=p; hence m=L and p=R. | Confirmed. |
| Willow-silver telemetry rejects Maple–Pine. | Restriction gives L=m+p and R=0. The distinct messages (m,p)=(0,0) and (1,1) both yield (0,0). | Confirmed. |
| Birch evidence justifies neither unconditional admission nor unconditional rejection. | It leaves six dictionaries: four admit Maple–Pine and two reject it. These counts enumerate possibilities and are not probabilities. | Confirmed. |
| Willow alone at known one settles admission. | Result (0,1) identifies Willow as silver and rejects the request. Result (1,0) leaves Maple or Pine as silver; either admits it. Results (0,0) and (1,1) contradict the stipulated surviving dictionaries. | Confirmed, with decoder qualification below. |
| Telemetry approval implies staffing approval in every alternative; the converse fails. | Each telemetry family is a strict subset of the staffing family. The two non-Birch, non-silver clients form the counterexample to the converse. | Confirmed. |
| The empty request and singletons are approved; three- and four-client requests are infeasible in both specifications. | Zero or one worker suffices for sizes zero and one. Every channel signature is nonzero. Two workers cannot complete more than two jobs, and two received bits cannot distinguish eight or sixteen arbitrary active messages. | Confirmed. |
| Line crossings are not clients, and a solid triangle does not imply approval of its three vertices. | Requests are subsets of the four stipulated client names. Both native capacity arguments reject size three. | Confirmed. |

## Independent algebra

I derived the following directly from the native equations over the field with two elements, rather than accepting the supplied readback's conclusions without checking.

The singleton signatures, in the order (L,R), are

- copper: (1,0);
- silver: (0,1);
- gold: (1,1);
- iron: (1,0).

Only gold yields the supplied Birch observation (1,1), so Birch must use gold. Bijections between the other three clients and the remaining three channels give exactly 3! = 6 surviving dictionaries. Fixing the client assigned silver leaves two dictionaries, differing by exchange of copper and iron.

For a pair of active channels, the receiver map is injective exactly when the two signature columns are linearly independent. Over this field, two nonzero columns are dependent exactly when they are equal: a nontrivial relation with just one nonzero coefficient would require a zero column, and the relation with both coefficients one requires equality. Consequently, copper–iron is the only rejected pair of distinct channels.

The Maple–Pine restrictions and explicit inverses or collision are given in the table above. They apply to both dictionaries in each silver-client class.

For any active set of size k, there are 2^k possible bit assignments and four possible received pairs. Thus k=3 and k=4 cannot admit injective recovery. This is a whole-request failure; no averaging or fractional recovery enters the proof.

Let C={Birch,Maple,Pine,Willow}, N={Maple,Pine,Willow}, and d be the client assigned silver. The exact admission families are

S = { Q subset of C : |Q| <= 2 },

T_d = { Q subset of C : |Q| <= 2 and N minus {d} is not a subset of Q }.

Thus T_d is a strict subset of S for each d. Both families reject every size-three or size-four request. Each T_d rejects a different named pair, so the statement that every dictionary has a rejected pair does not imply that one named pair is rejected in every dictionary.

I also executed a fresh, self-contained enumeration in the tool runtime using only the stipulated equations and assignment rules. It generated all client/channel bijections, retained those matching Birch's observation, generated all 16 client requests, and tested injectivity by comparing the received pairs for all active-bit assignments. Staffing was checked by generating all admissible assignments of the two named workers.

| Independent enumeration check | Result |
| --- | --- |
| Admissible worker assignments | 21 |
| Requests admitted by staffing | 11 |
| Disagreements with the staffing formula | 0 |
| Surviving installation dictionaries | 6 |
| Dictionary/request pairs checked | 96 |
| Requests admitted by each telemetry dictionary | 10 |
| Disagreements with the telemetry-family formula | 0 |
| Violations of telemetry approval implying staffing approval | 0 |
| Maple–Pine decision among surviving dictionaries | 4 approve, 2 reject |

The enumeration also checked every allowed sole-client known-one test. Birch leaves both decisions possible; Maple and Pine each have a (1,0) branch leaving both decisions possible. Willow has an approving (1,0) branch and a rejecting (0,1) branch. Therefore Willow is the only permitted single test that settles this request in every possible branch.

## Scope clarification: admission versus a client-labelled decoder

The original phrase “both requested clients' active bits” must be read relative to a fixed installation dictionary. It must not be read as asserting one client-labelled decoder valid independently of the missing dictionary. The native promise is exact recovery of every active native-channel bit when the receiver knows the active-channel list.

A successful Willow result (1,0) proves admission but leaves at least these two dictionaries possible:

| Dictionary | Birch | Maple | Pine | Willow |
| --- | --- | --- | --- | --- |
| A | gold | silver | copper | iron |
| B | gold | copper | silver | iron |

Both yield the stipulated Birch result and the same Willow test result. For the Maple–Pine request, both also give the same native active-channel list {copper,silver}. The received pair (L,R)=(1,0) uniquely gives the native values x_copper=1 and x_silver=0. Under dictionary A, the client-labelled values are (m,p)=(0,1); under dictionary B, they are (1,0).

Therefore neither the received pair, the native active-channel list, nor the successful Willow test supplies a dictionary-independent client-labelled answer. The Willow test settles the admission question asked in the figure; it does not settle that stronger decoding question. This qualifies the wording of the original prediction without changing any of its five answers.

## Readability assessment

The original readability report remains unchanged: all labels required for the figure questions were readable, and the drawn marks supported the recorded admission answers. The native readback clarifies what “active list” denotes. It is the active-channel list, not merely a list of active client names.

