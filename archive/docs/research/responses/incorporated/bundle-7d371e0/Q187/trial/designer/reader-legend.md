# Reader dictionary: heat and electricity request maps

Use this dictionary with the public native questions and `reader-packet.pdf`. It gives general decoding and reconstruction rules. It does not list the selected question answers.

## Native definitions

H is delivered heat in MW; E is delivered electricity in MW. B is boiler heat, T is independent generator electricity, and C is cogenerator electricity, in their respective MW units. Cogenerator heat is 2C. The complete native laws are H=B+2C, E=T+C, 0<=B<=6, 0<=T<=3, 0<=C<=3, and B+3T+4C<=F. The original fuel supply is F=12; the changed supply is F=11. Each request is known before its separate equipment rates are chosen. All quantities are real.

## Mark dictionary

| Mark | Exact reading |
|---|---|
| Horizontal position | Requested heat H; 23 mm per MW |
| Vertical position | Requested electricity E; 35 mm per MW |
| Solid polygon boundary and pale region | Simultaneous satisfaction of R1 through R6; the boundary is included |
| R1 through R6 labels | The certified native inspection rows listed below |
| Dotted rectangle P | Original independently varied request intervals, 2<=H<=6 and 1<=E<=3 |
| Open circle Q on the original map | The native request (H,E)=(5,10/3) |
| Dashed H=2E seam | The two formulas for the canonical native witness meet; it is not an additional feasibility law |
| Grid and tick labels | Coordinate lookup aids; they impose no plant constraint |

Colours only repeat line-style distinctions. Unequal axis scales are intentional. Unlabelled lengths, Euclidean angles, area, decorative page divisions and text placement have no additional native meaning. The viewports display the complete bounded feasible regions. The plot frame is not a native boundary. Coincident marks refer to the same native request; intended incidence is not a positive-separation claim.

## Six exact inspections

All six residuals must be nonnegative:

| ID | Residual |
|---|---|
| R1 | H |
| R2 | E |
| R3 | 6-H+2E |
| R4 | 6+H-2E |
| R5 | F-H-2E |
| R6 | 2F-H-6E |

R3 and R4 compare rates in heat units using the cogenerator's heat/electricity conversion. R5 is in fuel MW; R6 is twice a fuel-demand comparison, also in fuel MW. Numerical values use the native MW units. The complete exact native proofs are on the last PDF page.

## Native witness rule

For a point passing all six tests, with F=11 or F=12, choose

`C=min(H/2,E)`, `B=H-2C`, `T=E-C`.

If H>=2E this is C=E, B=H-2E, T=0. If H<=2E this is C=H/2, B=0, T=E-H/2. The two expressions agree on the dashed seam. This chooses as much cogeneration as the two requested outputs can accept. Its fuel is `max(H+2E,H/2+3E)`.

The six tests guarantee B<=6, T<=3 and C<=(H+2E)/4<=F/4<=3, as well as nonnegativity, both output balances, and the fuel bound. Thus every accepted point yields a complete native triple. This proof uses the two stated fuel supplies and is not a claim for arbitrary changed F.

## Native obstruction rule

Let f=B+3T+4C denote actual fuel power. Each displayed necessary relation follows from a native identity and a bound:

| ID | Exact native certificate |
|---|---|
| R1 | H=B+2C>=0 |
| R2 | E=T+C>=0 |
| R3 | H-2E=B-2T<=6 |
| R4 | 2E-H=2T-B<=6 |
| R5 | H+2E=f-T<=F |
| R6 | H+6E=2f-B<=2F |

If a request violates a row, substituting it in that row contradicts every possible native equipment choice. Equalities can be used in either direction; inequality multipliers in these additions are nonnegative.

## Reading instructions

1. Read the appropriate fuel-supply page. Locate H and E. Compare the request with the closed accepted region.
2. Evaluate the exact residual whenever equality or proximity to a line matters. Finite pixels do not distinguish every pair of real values.
3. For rejection, identify a negative residual and use its native certificate. For acceptance, apply the general native witness rule and substitute in the source laws.
4. For a rectangle promise, test its four corners against all six rows, or minimize each affine residual using the interval endpoints. Affine extrema occur at corners, so these tests establish the entire rectangle. Equipment rates may differ across requests.
5. For a marginal delivery question, use an admitted point on the vertical or horizontal line fixing the requested quantity, and report all its native rates and both delivered outputs.
6. For an upper-endpoint question, vary that rectangle edge, identify its limiting certified side, prove the rectangle at the proposed endpoint, and use a violated row to rule out every larger endpoint.

Two coordinate lookups and up to six side tests are charged per point. Exact arithmetic replaces ambiguous pixel comparison. Native lifting requires one division by 2, one minimum, one multiplication by 2 and two subtractions, followed by the requested native checks. A rectangle requires at most 24 corner-row tests or six endpoint-minimum calculations. Reading the other supply map or the dictionary incurs a page change.
