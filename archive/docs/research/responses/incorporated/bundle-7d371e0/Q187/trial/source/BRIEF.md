# Steady heat and electricity service

A plant is deciding which simultaneous heat and electricity requests it can promise to serve. Each request specifies delivered heat power \(H\) and delivered electric power \(E\), both measured in megawatts. The plant has a boiler supplying \(B\) megawatts of heat, an independent generator supplying \(T\) megawatts of electricity, and a cogenerator supplying \(C\) megawatts of electricity together with \(2C\) megawatts of heat.

All five quantities are real. Rates are continuously adjustable. All generated heat and electricity must be delivered to the customer. The complete steady operating laws are

\[
H=B+2C,
\qquad
E=T+C,
\]

\[
0\le B\le 6,
\qquad
0\le T\le 3,
\qquad
0\le C\le 3,
\]

\[
B+3T+4C\le 12.
\]

The last inequality limits total fuel power to 12 megawatts. The coefficients give the fuel power required by the respective equipment rates.

The customer chooses a request first. The plant may then choose its three equipment rates to meet that request. Those rates may be chosen differently for different requests. Each request is assessed as a separate steady operating condition.

## Fixed questions

1. The proposed service promise allows the customer to choose any heat request from 2 through 6 megawatts and, independently, any electricity request from 1 through 3 megawatts, including all endpoints. Can the plant meet every such simultaneous request? Give a reason covering the entire promise and equipment rates that establish feasibility where claimed.

2. Can the plant meet the simultaneous request \(H=5\), \(E=10/3\)? Also determine whether it can deliver \(H=5\) with some nonnegative electricity delivery, and whether it can deliver \(E=10/3\) with some nonnegative heat delivery. Give equipment rates for each feasible claim and a reason for each infeasible claim.

3. The available fuel power is reduced: replace only \(B+3T+4C\le 12\) by \(B+3T+4C\le 11\). Can the original service promise in Question 1 still be made? Give a reason and a failed request if there is one. With this reduced fuel supply, keep the heat requests from 2 through 6 megawatts and the lower electricity endpoint at 1 megawatt. What is the largest upper electricity endpoint for which every permitted simultaneous request can be met? Establish that the proposed endpoint works and that any larger endpoint fails.
