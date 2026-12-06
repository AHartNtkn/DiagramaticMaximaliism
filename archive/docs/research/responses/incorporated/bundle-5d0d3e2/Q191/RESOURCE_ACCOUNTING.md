# Complete reader cost and the frozen guide's component estimate

The apparatus used by the independent operator is unchanged. This note gives
the complete-call resource accounting, including work that the compact update
estimate in the frozen `OPERATOR_GUIDE.md` does not include. The delivered laws
have D=1 and D=2; the implementations also support nonzero constant profiles.

Let D be the calibrated polynomial degree, K the number of supplied run records,
L the sum of their absolute exponents, E a later native polynomial-input degree,
and B an upper bound on the bit lengths of the intermediate arithmetic values.
Use E=0 as a degree bound for the zero polynomial input.

| Work | Arithmetic/record count | Additional cost |
|---|---|---|
| Endpoint and moment updates | O(K(D+1)²) integer operations with the explicit generalized-binomial loop | Integer bit complexity; parsing integer exponents |
| Convert moments to D canonical signed columns | At most O((D+1)³) integer operations with the direct binomial implementation | Intermediate integer bits |
| Translate and glue summaries | At most O((D+1)³) integer operations | Intermediate integer bits |
| Produce the endpoint/column calibration polynomials | O((D+1)³) coefficient summands | Each summand can call `math.comb` and integer exponentiation, then multiply/add; these calls are not unit-cost primitives |
| Read q from calibrated signed heights | O((D+1)²) coefficient multiply/add terms after calibration | Integer bit complexity |
| Balance a target against the printed scales | O((D+1)³) rational operations after calibration | Numerator/denominator bit growth and gcd reduction |
| Apply to a later register pair | Constant-size chart arithmetic plus O(D+1) Horner terms after q is available | Native input and intermediate bit lengths |
| Apply to a later polynomial of degree E | O((E+1)²) translation summands plus polynomial addition | Binomial/power calls and coefficient bit lengths |
| Inject an arbitrary raw-register polynomial target | Explicit polynomial substitution and coefficient comparison | Native target degree, term count, expansion, coefficient bits and exponent handling |
| Emit a literal native witness | Exactly the reported number of unit commands | A compressed exponent does not perform those commands |

`read_history` computes final calibration/readback even for an empty history.
Its complete cost is therefore the update work **plus** this final work. The
O(KD²) expression in the frozen guide is a nonconstant-law update estimate, not
a bound on the complete Python call. The +1 extension above covers D=0.

If a scalar-arithmetic expansion is wanted, the coefficient-summand count
must be multiplied by the costs of computing a binomial coefficient and an
integer power for its arguments; multiplication, exact division and rational
gcd work must then be charged in bits. No claim about constant-time integer
arithmetic or unbounded-precision physical measurement is made.

## Stored evidence and physical marks

The mathematical summary is D+2 integers. The delivered trace-returning reader
also records O(K(D+1)) intermediate integer entries and O((D+1)²) calibrated
coefficients. Every target row operation is retained, requiring O((D+1)³)
rational entries. Serializing these records charges their full bit lengths.

For a history of L literal edges, endpoints have magnitude at most L,
the sum of absolute signed-column heights is at most L², and

\[
|\nu_k|\le L^2{L+k\choose k}.
\]

The diagram can therefore use growing integer labels instead of drawing every
unit cell. Drawing the cells explicitly can require O(L²) cells. A viewport
page limit changes which marks are visible, not which exact records exist.

For normalized column heights h_j, the independent rectangle construction has
literal length at most

\[
|a|+|b|+2\sum_j|h_j|+D(D+1),
\]

before adjacent cancellations. The reader records the actual normalized run
list and its literal length. Neither this method nor the prepared symbolic
solver is claimed to return a shortest history.

## Discovery and alternatives

The feature budget R bounds the number of feature coordinates and closure
rounds, not discovery time. A polynomial degree bound δ can grow to δ^k under
k pullbacks. Exact coefficients, monomial expansion and elimination remain
charged. The executable closure test assumes unbounded finite exact arithmetic;
external resource interruption would yield UNKNOWN, not a rank obstruction.

The Hénon horizon model charges input injection as evaluation of future
observables before a later path is selected. Its report separates injection,
matrix updates and readback. The nonlinear signed-area-board alternative
requires exact multiplication and growing integer labels. The growing-machine
alternative requires more tape cells and a disclosed number of local rule
applications; snapshot and address storage are explicit additional costs.
