# Preconstruction native role and clause audit

This audit is written before any engine run or substantive elimination. The only task inputs read, in order, were `DISCOVERY-GUIDE-FROZEN.md`, `ENGINE.md`, and `trial/source/BRIEF.md`. The engine implementation has not been read. No other source, private explanation, control, proposed figure, or prepared matrix was inspected.

## Native quantities and units

| Identifier | Native meaning | Unit | Domain | Purpose role |
|---|---|---|---|---|
| H | Heat power delivered to the customer | MW of heat | Real | Customer request coordinate; varied |
| E | Electric power delivered to the customer | MW of electricity | Real | Customer request coordinate; varied |
| B | Boiler heat power | MW of heat | Real | Equipment rate chosen after the request |
| T | Independent generator electric power | MW of electricity | Real | Equipment rate chosen after the request |
| C | Cogenerator electric power | MW of electricity | Real | Equipment rate chosen after the request |

The cogenerator heat rate is the expression `2*C`, measured in MW of heat; the factor 2 has unit MW heat per MW electricity. It is not a sixth independently adjustable quantity. In the fuel inequality the coefficients 1, 3, and 4 convert the equipment rates to MW of fuel power. The fuel supply 12 is a fixed native constant. In Question 3 only that constant becomes 11; it is not a varied unknown or an additional native quantity.

The ordered native identifier list is H, E, B, T, C, following the order in which the source introduces their symbols. Under the declared engine contract the equipment elimination order will therefore be B, T, C. This choice is a transcription convention, not a task-specific inspection choice.

## Complete source clause audit

| Source clause | Literal mathematical transcription | Status and reason |
|---|---|---|
| Each request specifies delivered heat H and delivered electricity E, both MW. | H and E are request coordinates. | Native definition; fixes units and varied roles. |
| Boiler supplies B MW heat. | Boiler heat rate is B. | Native definition; B is chosen. |
| Independent generator supplies T MW electricity. | Independent generator electric rate is T. | Native definition; T is chosen. |
| Cogenerator supplies C MW electricity together with 2C MW heat. | Cogenerator outputs are C and 2*C. | Native definition, expressed in the balance clauses below; C is chosen. |
| All five quantities are real. Rates are continuously adjustable. | `domain = real`. | Native assumption; no integrality or discretization. |
| All generated heat and electricity must be delivered. Heat balance. | `heat_balance: H = B + 2*C` | Native equality; no heat disposal variable or inequality. |
| All generated heat and electricity must be delivered. Electricity balance. | `electric_balance: E = T + C` | Native equality; no electricity disposal variable or inequality. |
| Boiler lower and upper rates. | `boiler_min: B >= 0`; `boiler_max: B <= 6` | Both are native assumptions. Splitting the chained bound preserves its conjunction. |
| Independent generator lower and upper rates. | `generator_min: T >= 0`; `generator_max: T <= 3` | Both are native assumptions. |
| Cogenerator lower and upper rates. | `cogenerator_min: C >= 0`; `cogenerator_max: C <= 3` | Both are native assumptions. |
| Total fuel power is limited to 12 MW, with the stated equipment coefficients. | `fuel_limit: B + 3*T + 4*C <= 12` | Native assumption. No replacement sum or aggregate inspection is inserted. |
| Customer chooses a request first; plant then chooses its equipment rates. | For each fixed (H,E), feasibility is `exists B,T,C . all native laws`. | Explicit native timing fixes the quantifier order. |
| Rates may differ for different requests; every request is a separate steady condition. | A promise is `forall (H,E) in the promised set . exists B,T,C . laws(H,E,B,T,C)`. | Native policy; it does not require one common equipment setting for all requests. |
| Question 3 replaces only the fuel inequality by a bound of 11 MW. | `fuel_limit: B + 3*T + 4*C <= 11` in `changed-native.json`; every other JSON field and clause is identical. | Explicit changed native assumption. No changed interpretation of rates or delivery. |

Nine native affine clauses are transcribed: two equalities, six individual equipment bounds, and one fuel bound. The two equalities will each require two oriented inequalities during the engine's normalization. The role list and real domain are metadata, not additional inequalities.

The source does not separately state H >= 0 or E >= 0 among its complete operating laws. These may be consequences of the balances and equipment lower bounds; this audit does not insert them as premises. No eliminated relation, resource inspection, chosen-probe list, source-specific concept label, or drawing convention is supplied to the engine.

## Question audit

Write `L12(H,E,B,T,C)` for the conjunction of the nine literal clauses above and `L11` for the conjunction after the one explicit fuel replacement. These abbreviations assert no eliminated relations.

1. The service promise asks whether `forall H in [2,6] . forall E in [1,3] . exists B,T,C . L12`. The endpoints are included and both intervals vary independently. Equipment rates witnessing feasible claims are required. A proof for only selected requests would not settle the promise.
2. The simultaneous request asks whether `exists B,T,C . L12(5,10/3,B,T,C)`. The heat-only attainability question is `exists E >= 0 . exists B,T,C . L12(5,E,B,T,C)`. The electricity-only attainability question is `exists H >= 0 . exists B,T,C . L12(H,10/3,B,T,C)`. These last two are separate existential questions; they do not ask the plant to discard the other output. The common two-coordinate feasibility relation can answer them by native witnesses or obstructions.
3. First decide the same full service promise with `L11`. Then determine the largest real endpoint e >= 1 such that `forall H in [2,6] . forall E in [1,e] . exists B,T,C . L11`. The requirement e >= 1 follows from its role as the upper endpoint of an interval whose lower endpoint is 1. The required proof must show feasibility for its entire rectangle and failure for every larger upper endpoint. No unknown e is multiplied by an unknown equipment rate.

## Epistemic and resource commitments

The units, laws, adjustment timing, and request bounds above are explicit source information. The variable identifiers, splitting of chained bounds, JSON ordering, names of constraints, use of one two-coordinate projection for several queries, and future graphical conventions are designer choices. Any later algebraic consequences, useful interpretations, simplification, or witness rule must receive a derivation and a worklog entry.

No substantive elimination, source-specific inspection, selected answer, or graphical medium has been calculated at this seal. The frozen resource contract is accepted: at most four A4 landscape main pages and two dictionary/proof pages, visible text at least 10 pt, and at least 4 mm between painted boundaries of distinct nonincident semantic ports. Exact rational labels and arithmetic may resolve boundary questions; pixels will not be claimed to decide arbitrary real comparisons. Production, formalization, derivation, simplification, native witness checks, drawing, and reader operations will be charged separately.
