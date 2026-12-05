# Declared extension of the maintenance-period task

## Timing and scope

This interval API is an additional native contract declared **after** the original `fresh_lattice.json` fixture and after the first generic-engine run. It was not part of the original held-out optimization request. No earlier fixture file has been altered to imply otherwise.

## Native request and response

A request specifies two native periods `lower` and `upper`, each dividing 72. A legal selected period `d` must satisfy both `lower | d` and `d | upper`, where `|` is integer divisibility. Among those native periods, return any period attaining the minimum tabulated rational score. If no native period satisfies the two divisibility conditions, return `NoFeasiblePeriod`.

Equivalently, the supplied native gcd operation defines `a ≤ b` by `gcd(a,b) = a`; the admissible selections satisfy `lower ≤ d ≤ upper`. This equivalence follows from the defining property of integer gcd. Both operation-table and integer-divisibility calculations were checked for all 144 ordered pairs in each of the three supplied native descriptions.

The returned selection retains the original exact integer-period identity. All previous gcd/lcm operations and score inspections remain legal. The extension asks for no new coordinate assignment, graph, capacities, encoding or decoder.

## Exhaustive direct native verification

`fresh_lattice_interval_oracle.json` enumerates every ordered pair of native endpoints. For each request it lists every feasible native period, the optimum rational score, and every minimizing native period. Its calculation uses integer divisibility and direct comparison of the supplied scores; it does not invoke the generic engine or a target method.

An interval is nonempty exactly when `lower` divides `upper`. Necessity follows by transitivity of divisibility. For sufficiency, `d = lower` is a feasible native period. Of the 144 ordered endpoint pairs, exactly 60 have a nonempty interval and 84 have an empty interval. These counts hold for the original fixture, its renamed description and the changed score table.

The original optimization request is the interval with endpoints 1 and 72. Direct native enumeration gives minimum score 7/2 at periods 18 and 36. Their later readings differ: `gcd(18,12) = 6` and `gcd(36,12) = 12`. Raising only the score of period 6 from 11/2 to 6 leaves this original request's minimum and minimizers unchanged.

## Route-fixture control

Independent native reachability exploration finds that every ordered pair of the sixteen native mechanism states is connected by a legal action sequence, both before and after connecting plate B to the reversing circuit. Thus all 256 individual reachability questions agree between those two native systems. The reachable observation set also agrees and has four members.

The shortest task trace from the declared start is the same in both systems:

`(2,released,A) --engage--> (2,engaged,A) --advance--> (3,engaged,A) --advance--> (0,engaged,A) --release--> (0,released,A)`.

The source change nevertheless affects promised future observations. From a released state, `calibrate; engage; advance` reaches detent 2 with plate A, but detent 0 with plate B in the reverse-wired system. The home lamps differ. In the decorative-plate system both plate orientations reach detent 2. Pairwise direct exploration of native action continuations finds eight equivalence classes of future observations in the decorative system, with two native records per class, and sixteen singleton classes in the reverse-wired system. `fresh_native_audit.json` records the native checks.
