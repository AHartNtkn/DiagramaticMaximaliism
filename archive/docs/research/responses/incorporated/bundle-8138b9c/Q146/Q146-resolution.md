# Q146 — Following a selection under partial observation

## Result

A display can preserve an individual selection exactly when every legal source history compatible with its complete observation transcript requires the same selected continuation at each promised reporting time. The correct finite state retains the actual control as well as the selected sheet, or the complete transport when any initial sheet may be queried later. Equal observations do not identify controls.

This criterion gives an exact finite synthesis procedure, an attainable register bound, source-history certificates, and prospective observation deadlines. The implementation supplies a producer, an independent checker, an actual-transcript reader, bounded-register synthesis, figures, and reader transcripts. The growing guarded-diamond family has the sharp joint bounds

\[
E\ge r,\qquad K+R\ge r,\qquad M\ge 2^r,
\]

where E counts additional informative branch readings, K counts prepositioned local sensor heads, R counts their retargetings, and M counts all distinguishable retained continuation states. The mandatory gate readings, public clock, initial selection, preprocessing, and evidence recovery are charged separately.

Two literal formulations need qualifications. A single fixed pair of histories need not defeat every adaptive sensor policy; a complete negative certificate can require a finite decision tree with a different conflicting pair at each leaf. An attainable repair requires an available observation capable of making the missing distinction. A priced complete sensor fallback gives a class in which a prospective repair always exists; deleting that capability can make repair impossible. Both points are proved below.

| Requested issue | Resolution |
|---|---|
| Entire paths determine unique continuations, but partial observations may not | Exact belief theorem, §1.2 |
| Physical distinctions, timing, and retained information | Finite minimax synthesis, register congruence, and sharp family bounds, §§1.3–1.6 and 3 |
| Square-root full turns, half-turns, equality, precision, landmarks, unordered pair | §2.1 |
| Cubic exchanges, equal counts, advance versus retrospective selection | §2.2; reusable switchboard |
| Adjacent-transposition baseline and retargeting | §1.6 |
| Hidden motion, aliased locations, and intermediate legality | Guarded diamonds, §3; additional driver-guard test, §6 |
| Removing a motion or a physical discrimination | §3.6 |
| Original source witnesses and observation deadlines | §§1.5, 1.8, 3.5, and actual-transcript examples |
| Equation/graph transfer and its costs | §4 |
| Same-information comparison with lifting, monodromy, filtering, and sensor search | §5 |
| Producer, independent checker, figures, reader transcripts | §6 and the accompanying files |

## Declared experiment and cost conventions

The effective input class consists of finite coverings of finite connected graphs, with a finite horizon H, finite observation alphabets, explicit legal travel and read times, and finite priced sensor catalogues. Arbitrary graph size and covering degree are permitted. Each source edge acts by a total permutation of the sheets. Additional time restrictions or guards on a specified physical sheet restrict legal executions; they do not change the edge permutation. Every admissible source prefix must extend to the declared horizon. Termination can be added as an explicit observed or hidden state; it is never inferred by silently discarding a dead path.

The executable graph class allows time-dependent edges, guards on one distinguished physical driver's sheet, and observation intervals of a specified positive integer span. Each interval reports the ordered word of non-silent events. A hidden edge emits nothing; several edges at different controls can emit the same symbol; finite precision is a relation assigning several possible symbols to one edge. A vertex-frame observation is obtained by giving each incoming edge the destination's frame relation. A finite calibration parameter that affects later readings must be included in the finite physical state. The per-reading error sets in the supplied examples permit adversarial choices without probabilistic assumptions.

The device receives the public tick schedule stipulated by the experiment. A schedule is never silently inferred from aliased events. A required answer cannot be skipped by choosing a longer interval. The chosen observation mode does not select or forbid a physical source move. The physical source selects any legal move; the observer selects only a permitted measurement. A local mode either works over every currently possible location, or its possible failure/out-of-range reports must be included. Finite protocol monitors can be included in the theorem's finite state. The delivered parser implements the time and driver guards just described.

Retargeting is permitted only in the experiments that explicitly allow it. The sharp family constructions assume that the scheduled inter-reading time is at least the specified positioning latency. The finite code charges each change of target and treats it as completed at the next declared read boundary. A slower actuator needs extra timing states and can lose feasibility. The initial positioning is charged as installation/setup, rather than as a retarget. Silent waiting still advances the known clock; reading a gate, frame, or branch is a separate operation.

The primary tracking task requires a persistent justified answer at the listed checkpoints and after the final checkpoint. It does not promise an exact position at unobserved intermediate times. At a graph query the answer is the actual control and selected sheet, or control and transport permutation. At the common returning controls the control coordinate is fixed. Finite-precision equation readings produce certified regions of possible values, with an identified sheet, rather than exact real coordinates.

Retained information includes the device register, a visible selection mark, any accessible event archive, and data encoded in sensor positions. The public clock and fixed immutable model are supplied and priced consistently in every comparison. For a fixed instance the initially selected sheet is part of the input. If a user supplies an arbitrary selection once and it later becomes unavailable, its storage is charged. Witness logging is distinguished from a minimal tracking register: an erased source word cannot in general be reconstructed from its final permutation.

The comparison keeps fixed the source motions, initial uncertainty, selection/query task, deadlines, observation precision, physical catalogue, and access to clocks or logs. Changing any one of them is an explicitly priced repair or a stated task relaxation.

## 1. Structural criterion, optimal observation, and memory

### 1.1. A finite input class that preserves the task

Let a finite directed multigraph have vertices `V`, directed moves `E`, and a fiber `[d]` at each vertex. Every edge `e:v→w` has a bijection `π_e:[d]→[d]`. If reverse travel is admitted, the reverse edge has `π_(e⁻¹)=π_e⁻¹`. The graph and these bijections specify a finite graph covering. A path determines its composite bijection uniquely.

A physical execution may obey an additional finite protocol, budget, or lifted-state guard. The guard restricts *legal executions*; it does not turn an edge's bijection into a many-valued continuation. A state for fixed initial selection is `(v,s,q)`, where `q` records every finite fact affecting later legality. It is unsound to discard `v` merely because two vertices give the same sensor report. If retrospective choice of any initial sheet is required, record the accumulated permutation `g` instead of just `s`; the target is `g`, or `(v,g)` if the current control must also be resolved. Use the subgroup of `S_d` generated by the edge transports, not automatically all `d!` permutations.

The target function `τ` states exactly what a correct display must determine. At a common returning control it can be the current sheet or transport permutation. At aliased, different controls it may need to include the control as well. An approximate geometric task must specify a coarser target or certified regions; finite measurement precision cannot silently be treated as exact real-valued output.

The permitted observation actions are a *finite supplied catalogue*. An action specifies physical sensor configuration, allowed location, acquisition time, observation precision, hidden travel allowance, and price. Retargeting from configuration `r` to `a` has its stated price. Nondeterministic finite-precision readings are represented by a set of possible report symbols, including all boundary cases.

Compile each action into a finite relation

\[R_a\subseteq X\times\Omega_a\times X.\]

Each triple has a concrete legal micro-path witness. For a bound `L`, enumerate paths of length at most `L`; for unrestricted hidden movement with finite observation state, compute reachability in the finite product of the plant and the observation automaton. Timing requirements and required output checkpoints remain part of the model. Changing the task's deadline or supplying an exact endpoint in only one comparison is not an improvement on the same task.

### 1.2. Exact tracking theorem

For belief `B⊆X` and report `o`, define

\[\operatorname{Post}_{a,o}(B)=\{y:\exists x\in B,\ (x,o,y)\in R_a\}.\]

Actions whose deployment is impossible at some `x∈B` are unavailable, unless deployment failure itself is explicitly modeled as a possible report. Empty successors are ignored.

**Theorem.** A given causal observation policy tracks the target at every required checkpoint exactly when `τ` is constant on each reachable nonempty belief at that checkpoint.

**Proof.** Induct on the observed transcript. Initially the belief is exactly the supplied initial uncertainty. The relation update gives precisely the final states of legal source histories with that action/report prefix. Thus a constant target gives a correct answer. If the target is not constant, choose two final states and their predecessor paths. Both histories produce the same entire observation transcript and policy actions, but require different outputs. A deterministic device has the same internal state on both. A randomized device that must be correct on every permitted random choice also cannot distinguish them: fix that choice. For probability-one correctness in this finite experiment, choose a seed outside the finite union of failure sets for the legal histories. This proves impossibility for every device using that policy's observations, regardless of computational resources or memory.

The paired-history formulation synchronizes two copies of the plant on a common report. A reachable pair with unequal targets is precisely an obstruction. Hidden moves and aliased observations are handled by the same relation; no gate-name assumption is used.

### 1.3. Synthesis, cost, and an attainable state bound

Let `H` be the finite horizon, `r` the current sensor configuration, and `c(r,a)` the supplied read/setup/retarget cost. At a required output time, unsafe beliefs have value infinity. With terminal value zero on safe beliefs, the recurrence is

\[V_t(B,r)=\min_{a\text{ available}}\left(c(r,a)+\max_{o:B_o\ne\varnothing}V_{t+\ell(a)}(B_o,r_a)\right),\]

where $B_o=\operatorname{Post}_{a,o}(B)$, $\ell(a)$ is the interval span, and $r_a$ is the resulting physical configuration (possibly unchanged). If report-specific cost is present, put it inside the maximum. Time-varying actions, allowed positions, and output requirements are included explicitly. The induction proving this recurrence is the usual finite minimax induction: a policy must select an action; nature may select any feasible report; the continuation is the corresponding smaller problem. Taking an action attaining the minimum constructs a policy attaining the value.

For fixed installed sensors this is an exact optimum over all causal policies with arbitrary computation and memory. Installation costs can be optimized by an outer finite enumeration of installation choices. Several resource bounds are handled by a vector of remaining budgets. There need not be a single vector dominating every achievable cost vector; keep the Pareto set or select a stated scalarization.

For `N=|X|` and `K` possible sensor configurations (including inactive), scalar additive finite-horizon optimization needs only `(t,B,r)`. Consequently the tracker at observation decision boundaries uses at most

\[(H+1)K(2^N-1)+1\]

states, where the last state is an unused-input sink. The retained bit bound is the ceiling of the base-two logarithm. If a separately supplied and charged step clock is used, the internal register width needs at most `K(2^N−1)+1` states. Pathwise resource constraints multiply the bound by the finite number of remaining-budget values.

For span-one atomic reports this bounds the complete tracking controller. For multi-tick acquisition, freeze the boundary tracker while a supplied finite acquisition machine records the pending mode, elapsed time, and partial report. If it has C_acq states, multiply the displayed state bound by C_acq. All acquisition buffers, timers, and physical configuration are charged. The policy cannot adapt or retarget using a partial report before the declared boundary. For the executable mode model, a concrete bound is

\[C_{\rm acq}\le1+\sum_a\sum_{j=0}^{\ell_a}\sum_{k=0}^j m_a^k,\]

where mode a has span ℓ_a and m_a distinct non-silent symbols: the acquisition state records a, elapsed j, and its buffered word of length at most j. The extra state is idle. Any further hardware state must also be included. Expansion into primitive ticks is equivalent only if those ticks do not add sensing decisions or outputs.

This bound is for tracking. Add the charged archive or predecessor DAG when exact acquired-history evidence must remain available. This is an attainable upper bound, not an assertion that all beliefs must be retained distinctly. It also does not make a memory state free merely because it is shown as a highlighted row or embodied in a sensor's current target.

### 1.4. The exact bounded-memory tradeoff

Specify `M` allowed register states. At each time, a controller table gives its next sensor action, its update on each possible report, and its displayed answer. Sensor configuration is either determined by this register or separately included in the charged retained state.

There are finitely many tables. For `A` actions, global report alphabet `Ω`, and target alphabet `Y`, one time layer has at most

`A^M · M^(M|Ω|) · |Y|^M`

choices. This crude finite bound suffices for decidability. Enumerate tables and propagate reachable plant/register pairs to check legality, output correctness, and worst-case cost. Iterating `M` from one to the belief bound yields the exact minimum memory and the exact Pareto tradeoff in this device class. The procedure can be expensive; no polynomial-time claim follows.

An equivalent structural criterion uses a successful policy's finite report-history tree. Assign each node a register label. Nodes with the same label and the same supplied clock value must:

1. choose the same action;
2. require the same output whenever an output is due;
3. send every report possible at either node to the one register label prescribed by the common update table.

Condition 2 means the *union* of their beliefs has a constant target, not that their beliefs are equal. Condition 3 is successor congruence. These conditions are necessary by determinism and sufficient by induction, so minimizing the number of labels over policies and legal assignments is exact.

For the implemented joint bound, each synthesis register records a map from possible physical states to their maximum compatible accumulated cost. The controller itself only retains the register label; the cost map is synthesis evidence, not extra runtime information available for action selection. On a permitted transition, add the common action cost and take maxima only among histories reaching the same next physical state and register. When registers merge, take pointwise maxima of their cost maps and require one physical configuration and one required answer. Enumerate all action assignments and report-successor partitions into the allowed number of registers. Nonnegative costs allow rejection as soon as any possible source history exceeds the budget. Finite horizon, finite alphabets, finite register bound, and integer cost bound make this search finite. Induction on the layers proves that every enumerated controller is checked against exactly its source histories; every permitted controller supplies one of the enumerated assignments. This is the algorithm in `tradeoff.py`.

Two histories that a bounded-memory controller merges can have different earlier reports. Their ambiguity is with respect to the retained state and public clock. If the complete earlier log is still accessible, it is part of the charged retained information and cannot simultaneously be declared erased. A resource-only failure, such as exceeding the price of a mandatory report, is certified by the necessary cost rather than by inventing an information-collision pair.

A graph of incompatible report histories gives useful lower bounds: if a common feasible report suffix forces different outputs, those histories cannot have the same retained state. A clique of size `m` gives at least `ceil(log₂ m)` bits. But partial legal languages make compatibility nontransitive, and a coloring need not respect successor congruence. A bare Myhill–Nerode count or graph-chromatic formula is therefore not the general memory optimum.

For an already selected sheet, a transitive monodromy action on `d` sheets requires `d` possible target states once all are reachable. For retrospective arbitrary initial choice, distinct transports attainable at the queried checkpoint must be distinguishable. This gives `|G|` target states only when every element of the actual monodromy group G is attainable by that checkpoint. At a bounded horizon use the size of the attainable set, which need not itself be a group. An archived loop word can substitute for a permutation register only when its storage and later replay cost are charged.

### 1.5. Necessary physical distinctions before a deadline

For a fixed finite schedule with deterministic observations, or independently selectable per-slot adversarial report choices conditional on the complete finite physical history, enumerate pairs of legal source histories requiring different outputs. A possible physical observation at a particular time separates a pair when their possible report sets are disjoint. Every bad pair must be separated by at least one acquired observation no later than its output deadline. This gives a hitting-set formulation over timely observation slots when the observations and schedule are fixed independently of their outcomes. With noisy readings, overlap rather than equality defines nonseparation; with correlated readings, this elementary hitting-set test must be replaced by the full product-state test of jointly feasible report vectors. For example, vectors {00,11} versus {01,10} are jointly disjoint although no single slot separates the histories.

For adaptive sensing, the exact structure is the belief AND/OR game above. Its policy tells the designer what must be read before entering a region where all allowed later reports coincide. A posterior endpoint measurement cannot recover a distinction after every possible continuation has reconverged observationally.

**Important quantifier limit.** If no adaptive policy works, a single fixed pair need not refute every policy. For example, let the target be one of `{a,b,c}` and permit exactly one binary reading. Sensor `S_a` isolates `a`, `S_b` isolates `b`, and `S_c` isolates `c`. Every pair is separated by some sensor, yet no one sensor identifies all three possibilities. An impossibility certificate for the whole device class is an AND/OR counterstrategy: for each available action choose a losing feasible report; each leaf supplies two concrete compatible histories. Each individual failed design does have a pair. Two timely readings or one ternary sensor is an attainable repair in this example.

### 1.6. Sharp returning-loop baseline and a stronger tradeoff

Use sheets `0,…,d−1`. Loop `j` swaps `j` and `j+1`; idle is the identity. Assume H ≥ 1 and start at s at least H sheets from both ends. A passive sensor assigns each loop and idle one symbol and keeps that assignment until retargeting.

For a block of `h` ticks, the relevant transpositions are

`j=s−h,…,s+h−1`.

There are `2h` of them. Each has an endpoint reachable from `s` by at most `h−1` adjacent swaps. For any two distinct relevant loops, follow a common prefix to such an endpoint of the first loop. The two loops have different actions there, even when they share that endpoint. If their reports agree, appending those two choices gives identical observations and different selected sheets. The same argument separates each loop from idle. Thus at least `2h+1` symbols are necessary. Assigning a private symbol to every relevant loop and the idle symbol to all remaining loops is sufficient: before every tick in the block, every loop capable of moving the current sheet is relevant. This includes the equality case and gives the exact count.

A current interior sheet has three one-step outcomes: left, unchanged, right. Retargeting before every tick therefore requires and suffices with three symbols, provided the sensor maps all nonincident loops to the unchanged symbol. A mode identifying the current neighbors is retained information, even when physically embodied in the sensor setting.

More generally let the sensor have at most `K` symbols and put `q=floor((K−1)/2)`. For `K≥3`, the exact minimum worst-case number of retargetings over `H` ticks, excluding initial setup, is

\[R_{\min}(H,K)=\left\lceil H/\lfloor(K-1)/2\rfloor\right\rceil-1.\]

**Lower bound.** At a sheet `u`, each incident loop must have a globally private symbol. Any different loop or idle with its symbol has a different effect at `u`. Since idle uses one symbol, at most `K−1` loops can be globally private. In the consecutive run of private loop indices around `u`, let there be `a` toward the left and `b` toward the right. Then `a+b≤K−1`. An adversary walks toward the nearer end. After at most `min(a,b)≤q` ticks, another tick requires a nonprivate incident loop, so the device must retarget beforehand. Retargeting earlier cannot lower its count. Repeat this adversarial choice after each retargeting. The initial distance assumption keeps every state interior for the relevant remaining time.

**Upper bound.** At each configuration choice put q_block = min(q, number of remaining ticks). Give private symbols to the 2q_block adjacent transpositions around the known current sheet and group every other loop with idle. The initial distance assumption guarantees those loops exist. Retarget after each full q-tick block, with no retarget after the shortened final block. This reaches the bound. For `K<3`, an interior tick is impossible.

The lower bound holds with unlimited memory because each contradiction uses two histories with the same entire report prefix. A storage upgrade alone cannot compensate for those aliased physical moves.

### 1.7. Why named hidden-loop criteria are weaker

Suppose hidden travel is reversible, each hidden segment's endpoints are known, and observed directed gates have unique identities. If every closed walk in the reachable hidden subgraph acts trivially, then two hidden paths `p,q` with the same endpoints have equal transports: `p q⁻¹` is a closed walk. Each hidden segment therefore has a well-defined transport, and the observed gate sequence suffices for all-sheet tracking.

Reversibility or use of all topological closed walks matters. A directed diamond `u→a→v`, `u→b→v` can have unequal route transports and no directed cycle. Testing only legal directed cycles would then falsely declare success.

Known physical endpoints matter as well. When two distinct endpoints have the same report, their paths need not be comparable by a hidden loop with the same endpoints, and their legal future moves can differ. The exact paired-history/belief criterion retains this information and handles the aliased case.

### 1.8. Source histories, figures, and their costs

For a fixed observed action/report transcript, retain the time-unrolled predecessor DAG: row `t` has one vertex per compatible physical state, and every legal predecessor transition consistent with the report is an arrow. Include the actual control, sheet/permutation, move identity, report, and calibration key. Merging identical full Markov states at a common time does not introduce false paths: every concatenation of an incoming legal prefix and an outgoing legal suffix is legal. Merging merely equal sheet labels at different controls can introduce false paths.

Tracing arrows backward yields concrete source histories for every possible answer. These are histories compatible with the data, not a claim about which hidden history physically happened. Retaining all predecessor arrows describes all bounded histories without expanding them into a tree. A canonical predecessor per reachable state suffices to provide one witness per current target, but it does not enumerate all histories.

Let W be an upper bound on the number of distinct witnessed interval executions for any chosen mode and tick, counting the full source edge path and allowed emission sequence as well as the endpoints. The complete time-unrolled evidence DAG uses at most O(HW) transition records. The smaller O(H|R|) count for endpoint triples applies only when one canonical micro-path witness is kept per triple; it does not enumerate every compatible source history. A witness has `H` macro-transitions, plus the lengths of their certified micro-paths. A supplied observation transcript is input data whose storage/replay cost must be charged. A finite-memory tracking register alone need not preserve enough information for later source-history reconstruction.

### 1.9. An attainable repair requires an attainable sensor

For an arbitrary restricted sensor catalogue, an always-return-a-repair requirement is false. Two different transports may produce identical reports under every allowed action. To guarantee a repair, the input class must include a priced fallback that records every legal micro-edge identity in time, or another certified policy known to separate every required target. With the edge-recording fallback, unique path lifting proves correctness; the installation, reads, retargeting, register, and archive costs are explicit. The repair is prospective and can be used on a rerun. It cannot retroactively recover an erased distinction after observational reconvergence.

If no such fallback is admitted, the correct result is either an in-class repair found by synthesis or a certificate that no permitted repair exists. This is a mathematical limitation, not a reason to silently enlarge the sensor catalogue.

## 2. Equation controls

### 2.1. Square roots on the circle

Write the control as `w(t)=exp(i θ(t))`, where `θ` is its real lift starting at a known `θ(0)`. For an initially selected square root `z(0)`, its unique continuation is

\[
z(t)=z(0)\exp\!\left(\frac{i}{2}(\theta(t)-\theta(0))\right).
\]

Indeed, this expression is continuous, has the given initial value, and its square is `w(t)`. A second continuous root differs from it by a continuous function into `{+1,-1}`; that function is constant and equals `+1` initially. Thus the continuation is unique.

A full positive turn changes `θ` by `2π` and multiplies the selected root by `-1`. From `w=1`, the two half-turns `θ(t)=πt` and `θ(t)=-πt`, `0≤t≤1`, both end at `w=-1`; from `z(0)=1` they end respectively at `i` and `-i`. The unordered root sets agree at both endpoints.

#### 2.1.1 Exact-frame device and its sharp threshold

The path is piecewise continuously differentiable, and in each sampling gap `[t_k,t_{k+1}]` its angular total variation is at most `V_k`. Both directions and idle motion are legal. The device knows the sampling times, reads the control exactly at those times, and receives nothing else. Its output is required at those times. No bound is placed on its computation or retained information.

If `V_k<π`, let `d_k` be the unique real number in `(-π,π)` satisfying

\[
e^{id_k}=w(t_{k+1})/w(t_k).
\]

Then `θ(t_{k+1})-θ(t_k)=d_k`: every other representative differs by a nonzero multiple of `2π`, and hence has absolute value greater than `π`. Updating the selected root by `exp(i d_k/2)` is therefore exact.

This condition is sharp as a uniform guarantee. If a gap permits total variation `π`, the two half-turns above give identical frames and different required answers. Unlimited computation or memory cannot separate identical observation transcripts. When the bound is exactly `π`, a particular gap remains unambiguous unless its exact endpoint controls are antipodal; antipodal endpoints admit both increments `+π` and `-π`.

For the speed contract `|θ'(t)|≤Ω` and a maximum sampling gap `Δ`, the sharp worst-case condition is

\[
\boxed{\Omega\Delta<\pi.}
\]

Equality fails under the stated closed speed bound. This is a symmetric-motion condition. It must not be quoted unchanged for a device that is promised a direction of motion: under `0≤θ'≤Ω`, the corresponding exact-frame threshold is `ΩΔ<2π`, and equality aliases idle with a full turn.

#### 2.1.2 Finite precision: what is determined

Use the following explicit bounded-error device. At each frame it reports `y_k∈R/(2πZ)`, and there is an error `e_k∈[-ε,ε]` with

\[
y_k\equiv\theta(t_k)+e_k\pmod {2\pi},\qquad 0\le\epsilon<\pi/2.
\]

All errors satisfying this closed bound are permitted. In particular, both extremal errors are legal. The report alphabet may be a fixed even number of evenly spaced angles, provided its cells cover the circle; the counterexample below uses only the reports `0` and `π`. This model includes calibrated measurement noise. It is not the same as a noiseless deterministic half-open quantizer, whose boundary convention must be checked separately.

Suppose each gap has angular variation at most `V`. Choose the real lift `ŷ_0` of the first report within `ε` of the known initial angle. Repeatedly add the principal report difference in `(-π,π)`. If

\[
\boxed{V+2\epsilon<\pi,}
\]

then the resulting real values satisfy `ŷ_k=θ(t_k)+e_k`. To prove this, the actual change of the noisy lifted angle is

\[
(\theta(t_{k+1})-\theta(t_k))+(e_{k+1}-e_k),
\]

whose absolute value is at most `V+2ε<π`. It is therefore exactly the principal report difference. Induction proves the claim. The error does not accumulate: it remains `e_k`, because the successive error differences telescope.

The displayed selected root is the arc

\[
\left\{z(0)e^{i(\vartheta-\theta(0))/2}:
   \vartheta\in[\widehat y_k-\epsilon,\widehat y_k+\epsilon]\right\}.
\]

It has angular radius `ε/2`. For each control consistent with this lifted interval, the correct member of its two-root set is determined. Exact coordinates are not determined unless a subsequent exact control read is supplied. Two lifts of the same control cannot both lie in this interval, because their separation would be at least `2π`, whereas its length is `2ε<π`.

This strict threshold is also necessary for a uniform guarantee over arbitrary-length runs in the stated device class, for `V>0`. Assume `V+2ε≥π`. Starting from the common exact angle `0`, make two legal motions ramp to `+ε` and `-ε` in sufficiently many gaps, with report `0` throughout. Then make the single changes

\[
\epsilon\longmapsto\pi-\epsilon,
\qquad
-\epsilon\longmapsto-\pi+\epsilon.
\]

Each has absolute size `π-2ε≤V`; both new controls permit report `π`. Finally ramp to `+π` and `-π` in sufficiently many gaps, with report `π` throughout. All ramp increments can be made at most `V`. The complete report sequences coincide. Initial controls and selected roots coincide. Final actual controls are both `-1`, but the selected roots are `i` and `-i`. Even an exact final control read does not repair the lost distinction.

At the equality `V+2ε=π`, the critical middle gap and the two extremal measurement errors attain their allowed bounds, so ambiguity is present. A concrete certificate in units of `π` is

| Item | Initial | Frame 1 | Frame 2 | Final |
|---|---:|---:|---:|---:|
| First true lift | 0 | 1/10 | 9/10 | 1 |
| Second true lift | 0 | -1/10 | -9/10 | -1 |
| Common report | 0 | 0 | 1 | 1 |

Here `ε=π/10` and `V=4π/5`. The runnable checker `equation_checks.py` verifies the bounds with rational arithmetic and verifies that the final lifts differ by `2π`.

For a speed bound, replacing each old gap by `r` equal gaps repairs the worst-case guarantee precisely when

\[
\Omega\Delta/r+2\epsilon<\pi.
\]

The smallest such positive integer is `floor(ΩΔ/(π-2ε))+1`. This repair uses the speed bound, not merely an aggregate travel bound that could concentrate all travel into one subinterval. Improving physical precision is the alternative: for a fixed gap, it requires `ε<(π-ΩΔ)/2`.

For an `m`-level angular report with quantization contribution `π/m` and calibrated noise bound `η`, one may set `ε=π/m+η`. The sufficient and worst-case sharp contract for the bounded-error model becomes

\[
\Omega\Delta+2\pi/m+2\eta<\pi.
\]

Under a bit-counting report cost, reading one report costs `ceil(log₂m)` bits. The construction retaining the previous report and the square-root branch uses at most `m·2` discrete states, or `ceil(log₂(2m))` fixed-width bits; this is an attainable upper bound, not a claim that every motion contract requires all these states. A whole winding number is unnecessary. If a previously retained report or a control read is supplied free to one design, it must be supplied free to every comparator. Returning a numerical root arc also incurs the stated root-evaluation and drawing cost.

#### 2.1.3 A landmark alternative

Choose one cut point `g` on the circle. Reporting controls are required to avoid that point. On `S¹\{g}`, choose a continuous root section `s_g`. The selected root has the form `σs_g(w)` with `σ∈{+1,-1}`. Each transverse passage through the cut flips this sign. Therefore a reliable sensor that detects every crossing of this single point, even without reporting direction, suffices: toggle one retained bit for every event and combine it with the current control read. Only crossing parity matters.

The regularity contract here is that each finite run has finitely many crossings, tangential touches are not falsely counted as passages, and the sensor misses no passage. Endpoint hits need a separately specified one-sided convention; excluding them is simpler. This ideal event contract permits arbitrarily long hidden travel. With no such sensor and unrestricted hidden travel, idle and a full turn are indistinguishable, so one landmark is minimal within this point-detector class.

Finite location calibration can also be stated exactly. Let the physical detector be at an unknown but fixed point in an arc `J` of angular radius `η`. Require every reporting interval of possible controls, including the initial one, to be disjoint from `J`. Then the parity of crossings of any two candidate detector points in `J` is identical: their parities differ by whether the path's two endpoints lie on opposite sides of the arc joining those points, and neither endpoint lies in that arc. Thus the detector's parity is valid for the nominal cut. The finite-precision root output remains an arc. This does not cover a drifting detector or missed events.

A bound on angular speed alone does not provide a positive lower bound on the time between two crossings of one point: small reversals near the point can produce crossings arbitrarily close in time. A detector with dead time needs an additional separation or dwell contract. Its reliability cannot be inferred from the speed bound alone.

#### 2.1.4 Changing the task to the unordered pair

At a reporting time the desired answer is now simply `{z:z²=w}`. It depends only on the present control, and all square-root monodromy acts trivially on this unordered pair. The crossing-parity observation and its branch bit can be dropped. The frame-spacing restriction imposed solely to retain individual identity can also be dropped. The current control read and its precision cost remain; a noisy current control yields the corresponding set of possible unordered root pairs.

### 2.2. Cubic roots

![Reusable cubic loop gates and traced equal-count histories](figures/cubic_switchboard.svg)

Let `f(z)=z³-3z`, and put `B=C\{-2,2}` and `E=f⁻¹(B)=C\{-2,-1,1,2}`. The derivative is `f'(z)=3(z²-1)`, so it is nonzero above `B`. The polynomial equation has three simple roots for each `w∈B`. Local inverse branches, together with `|f(z)|≥|z|³−3|z|→∞`, give the three-sheet covering: roots cannot escape to infinity as `w` varies in a sufficiently small neighborhood. At the base control `w=0`, label the roots

\[
L=-\sqrt3,\quad M=0,\quad R=\sqrt3.
\]

#### 2.2.1 Deriving the two exchanges

At the critical root `z=1`, write `z=1+u`. Direct expansion gives

\[
f(1+u)+2=3u^2+u^3=u^2(3+u).
\]

Near `u=0`, an analytic square root of `3+u` exists. The coordinate `v=u√(3+u)` is locally invertible because its derivative at zero is `√3`. Hence the local equation is exactly `w+2=v²`. A simple loop of `w` around `-2` exchanges the two signs of `v`; the third root remains on its analytic inverse branch. Along the real segment from `0` towards `-2`, the roots initially named `M` and `R` meet at `+1`. The third root tends to `-2`, as also shown by

\[
f(z)+2=(z-1)^2(z+2).
\]

For a fully explicit identification along the stem, `f` is strictly increasing on `(-∞,-1)`, strictly decreasing on `(-1,1)`, and strictly increasing on `(1,∞)`. Its three real inverse branches on `(-2,2)` therefore satisfy `L(w)<-1`, `-1<M(w)<1`, and `R(w)>1`. Their limits as `w` decreases to `-2` are `-2,+1,+1`. Consequently the standard based loop `α` around `-2` acts by `(M R)`.

At the critical root `z=-1`, write `z=-1+u`. Now

\[
f(-1+u)-2=-3u^2+u^3=u^2(u-3).
\]

With `v=u√(3-u)`, the local equation is `w-2=-v²`, so a loop around `+2` exchanges the two local roots. Along the real segment from `0` towards `+2`, they are the roots initially named `L` and `M`; the third root tends to `+2`. Thus the standard based loop `β` around `+2` acts by `(L M)`.

These are based loops with stems along the real interval to the near side of the relevant critical value. Arbitrary stems that wind around the other critical value can conjugate the permutation, so the stems are part of the input.

For explicit actual source paths, use `ρ=1/2`, run each loop over `0≤t≤3`, and define

\[
\alpha(t)=
\begin{cases}
-3t/2&0\le t\le1,\\
-2+\tfrac12e^{2\pi i(t-1)}&1\le t\le2,\\
-3(3-t)/2&2\le t\le3,
\end{cases}
\]

\[
\beta(t)=
\begin{cases}
3t/2&0\le t\le1,\\
2-\tfrac12e^{2\pi i(t-1)}&1\le t\le2,\\
3(3-t)/2&2\le t\le3.
\end{cases}
\]

They avoid both singular values, remain at distance at least `1/2` from them, and return to zero. Each radius-`1/2` circle can be shrunk along its stem to a sufficiently small local circle without crossing a singular value. The induced permutation is constant during this deformation: lifted endpoints depend continuously on the deformation parameter and range over the discrete fiber over zero. Thus the local calculations apply to these explicit paths. Concatenating them gives actual continuous histories realizing every word used below. The algebraic local exchanges justify their sheet relations.

#### 2.2.2 Equal counts do not preserve transport

Words are written in chronological order: `αβ` means first `α`, then `β`, and its permutation is `β∘α`. The complete transport tables are

| Initial root | After `αβ` | After `βα` |
|---|---|---|
| `L` | `M` | `R` |
| `M` | `R` | `L` |
| `R` | `L` | `M` |

Both histories have one loop of each kind and identical endpoint controls after every loop. Every frame showing just the root set is also identical. Nevertheless all three individual continuations differ. Counts are therefore insufficient, even when they are exact. Distinguishing the first loop in time, while retaining the fact that the two loop counts are each one, settles this particular pair. A distinction first attempted after both loops have disappeared cannot reconstruct their order from the endpoint drawing.

#### 2.2.3 A chosen root versus a choice made after the run

If `L` is chosen before the run, the sufficient semantic statistic is its current image `P(L)`, which has three possible values. With idle available, these three values are reachable at one common horizon. Any two such values require different current answers, so three distinct states are necessary unless other retained observations already distinguish them.

If the reader may choose any initial root after the run, the required statistic is the whole permutation `P`. The two generators produce all six elements of `S₃`; allowing idle makes all six reachable at a common horizon of three steps. Distinct permutations differ on at least one initial root. Thus six distinguishable retained states are necessary and sufficient when no external count, parity, or action log is supplied. Fixed-width registers require respectively two and three bits. The displayed diagram and any retained action log are information too and must be charged, rather than omitted from this comparison.

There is a material caveat when counts are already supplied. Every non-idle loop above is a transposition, so

\[
\operatorname{sgn}(P)=(-1)^{\#\alpha+\#\beta}.
\]

In `S₃`, one root's image together with this sign determines the entire permutation. Proof: if `P` and `Q` have equal sign and agree on a root, then `Q⁻¹P` is an even permutation fixing that root. The only such permutation is the identity, since the other two even permutations are 3-cycles. Therefore `P=Q`.

For the initially selected root `L`, the reconstruction table is

| `P(L)` | Even `P`: outputs `(P(L),P(M),P(R))` | Odd `P`: outputs `(P(L),P(M),P(R))` |
|---|---|---|
| `L` | `(L,M,R)` | `(L,R,M)` |
| `M` | `(M,R,L)` | `(M,L,R)` |
| `R` | `(R,L,M)` | `(R,M,L)` |

Thus a free count/parity record can erase the claimed additional-memory requirement for post-run choice. If a clock reveals the number of steps and every step is known to be a non-idle loop, it already supplies this parity. The comparison must preserve that information. Conversely, with idle allowed and no count record, `idle` and `α` both leave the initially selected `L` fixed, while they require different answers to a later query about `M` or `R`. This is a legitimate one-root versus all-roots separation in the declared device class.

Equal-count words that induce distinct cubic permutations differ on every root. There cannot be an equal-count pair that agrees on the selected root but disagrees on another, because equal counts imply equal sign and the preceding proof applies. For example, counts `(2,2)` permit all three even permutations, realized by `ααββ`, `αβαβ`, and `βαβα`. Knowing one initial root's final image separates these three.

The state needed to answer a continuation query is different from the information needed to recover its actual source word. For example, `idle` and `αα` induce the same transport. If the requested witness is the original source history, it must be logged or retained through predecessor pointers; the final permutation alone cannot reconstruct it.

#### 2.2.4 Reusable figure and reader transcript

`figures/cubic_switchboard.svg` supplies reusable `α` and `β` tiles, both equal-count orders, all three identity-labelled strands, and an initially selected `L` in gold. A line crossing is not a junction. A reader carries the same token through the crossing, never changes to another stroke, and joins each outgoing row to the equally named incoming row of the next tile.

Fresh-word transcript for `βαβ`:

1. The reader places the selected `L` token on row `L` at the initial frame.
2. At `β`, the table sends `L` to `M`.
3. At `α`, it sends the current row `M` to `R`.
4. At the final `β`, row `R` stays `R`.
5. Hence the selected initial `L` ends at `R`. The complete simultaneously traced outputs are `(R,M,L)`.

For a post-run query about initial `M`, the reader instead follows its blue identity-labelled strand: `M→L→L→M`. This is a query about the initial token, not about whichever token happens to occupy row `M` in the last frame. If only the chosen gold strand was retained and no parity record was supplied, a general post-run query is not justified. If the count record is supplied, the reconstruction table gives the justified answer and its cost must remain in the comparison.

## 3. A growing family with hidden motion and aliased gates

![One guarded stage, legal branch incidence, and its observation deadline](figures/guarded_stage.svg)

### 3.1. Input, lifts, observations, and admissible runs

Fix an integer r ≥ 1. Use sheet labels `F₂^(r+1)` with basis e₀,…,eᵣ. Coordinate 0 is called the parity coordinate. There are controls c₀,…,cᵣ and uᵢᵇ,vᵢᵇ for 1 ≤ i ≤ r and b ∈ {0,1}. Stage i has the two routes

`c_(i−1) —h_i^b→ u_i^b —a_i^b→ v_i^b —d_i^b→ c_i`.

The local bijections are

- hᵢᵇ: x ↦ x;
- aᵢᵇ: x ↦ x + b eᵢ;
- dᵢᵇ: x ↦ x + b e₀.

The underlying control graph is the undirected graph obtained by adjoining reverse orientations. Each reverse edge carries the inverse bijection. This gives an ordinary finite covering of a connected graph. Each edge relation is a total bijection; no sheet-dependent partial relation has been smuggled into the covering. The covering's total graph need not be connected, and the problem requires only that the control graph be connected.

The motion protocol fixes three forward travel slots per stage and any necessary stationary read windows at the u-controls. Those holds have a specified schedule and introduce no further source choice or edge symbol. Travel is exactly three forward edges per stage; the only variable choice is bᵢ, independently at each stage. Reverse edges remain part of the topological input but are forbidden by this finite-run protocol.

The h-edges produce no event. All a-edges produce the same symbol α, and all d-edges produce the same symbol β. Unsupplemented frames at every u- and v-control produce the same symbol *. At cᵢ the two source histories have literally merged to the same control. The stage number and position within its three-edge schedule are supplied by the protocol clock. If instead they are read from a frame, that frame must be charged.

Tracking output is required after every α and β event, and once more on request after the run. The fixed-selection task initially selects x = 0. The output is the actual label x in the fibre over the current control, not a fresh ordering of an unordered solution set.

### 3.2. Why incidence of the intermediate control matters

For a stage starting on sheet q, the only two *complete* lift displacements are

`0` and `eᵢ + e₀`.

After α, the possibilities are q and q + eᵢ. After β, they are q and q + eᵢ + e₀. The source paths are respectively

`hᵢ⁰ aᵢ⁰ dᵢ⁰` and `hᵢ¹ aᵢ¹ dᵢ¹`.

The edge aᵢ⁰ ends at vᵢ⁰, so it cannot be followed by dᵢ¹, whose source is vᵢ¹. Similarly aᵢ¹ cannot be followed by dᵢ⁰. A method that forgets controls and composes the two alias classes as arbitrary permutation sets admits the spurious complete-stage displacements eᵢ and e₀. These are not source histories in this graph.

The hidden subgraph consisting of h-edges is a forest, and all its local permutations are identities. Every hidden loop acts trivially. Nevertheless, the two aliased physical locations of α and of β permit different legal complete lifts. Thus a criterion restricted to uniquely named gates plus hidden-loop holonomy does not settle this example.

After stages 1,…,t, the exact selected sheet is

`x_t = (b₁ ⊕ … ⊕ b_t, b₁,…,b_t,0,…,0)`.

There are exactly 2ᵗ reachable sheets. Their complete source histories are in bijection with the branch words b₁…b_t. With only the mandatory αβ event word, all 2ᵗ histories remain compatible.

### 3.3. A concrete sensor class with a sharp hardware bound

A local head has one stage address i. It can distinguish uᵢ⁰ from uᵢ¹ during the hold immediately before aᵢᵇ. At any other stage its read is uninformative. It does not inspect a sheet. An addressed head can output 0 or 1 in one exact read. This is a supplied physical discriminator: the claim is conditional on the input containing it. Neither the display nor a new label manufactures this physical information.

There are K independently addressable heads. Each initial head assignment costs one head installation. A change of one head's stage address costs one retarget. At most R retargets are allowed. No head reads two stages in one exposure. Retargeting is permitted between stages, and its latency must fit that interstage interval. Branch reads must complete before the α gate. An absent/late read cannot be recovered from any sensor permitted after β. The model gives each stage enough dwell time for one head read; the designer must otherwise supply a larger dwell time or an additional gate sensor as a separately costed repair.

The device may choose placements and retargets adaptively from all prior observations. Let E be the number of additional informative branch reads, not the mandatory α/β reports. Let M be the maximum number of retained device states at the post-run query. Display state, stored event records, actuator configurations, and any external scratchpad available at that query all count toward retained information. A fixed clock and compiled sensor schedule do not depend on the branch word and do not encode it.

For the fixed initial selection 0, exact tracking throughout every admissible run is feasible if and only if

\[K\ge1,\qquad E\ge r,\qquad K+R\ge r,\qquad M\ge2^r,\]

assuming K ≤ r without loss and the stipulated read/retarget latencies fit. Equivalently, r branch bits must be acquired, r distinct stage addresses must be visited, and at least r bits of data must survive the run. This is a sharp simultaneous bound for this stated sensor/device class.

#### Necessity

Fix a stage i. Before its hidden fork, executions with bᵢ = 0 and bᵢ = 1 have identical histories. Unless an informative discriminator at stage i is read before α, their observations remain equal through α, while their selected sheets differ by eᵢ. Thus the required α output is impossible for at least one execution. Every stage needs a read, so E ≥ r.

An initial head assignment covers at most one stage, and a retarget covers at most one previously uncovered stage. Even if the policy is adaptive, every run must cover all r stages. Hence K + R ≥ r and K ≥ 1.

After the final gate there are 2ʳ possible selected-sheet labels. A deterministic correct device must be in different retained states for any two branch words, because no subsequent input reveals their difference and the post-run query asks for different labels. Therefore M ≥ 2ʳ. A randomized device required to be correct on every run with probability 1 cannot bypass the same lower bound: fix any random seed on which all finitely many runs are correct.

#### Attainment

Preposition heads at the first min(K,r) stage addresses. Read the corresponding branch bit at each stage. Move a head to every later stage before that stage begins. Exactly max(0,r−K) retargets suffice. Store the branch bits b₁,…,bᵣ in r bits and compute the fibre label from them and the known phase. Before α of stage i, retain bᵢ. After α, set coordinate i to bᵢ; after β update coordinate 0 by XOR with bᵢ. The r-bit branch register suffices because every other sheet coordinate is a known function of its value and the phase.

This yields E = r, R = max(0,r−K), and M = 2ʳ simultaneously.

#### Costs kept separate

A scalar objective can use

`C_model + C_selection + 2r c_event + r c_branch + K c_head + max(0,r−K) c_retarget + r c_retained_bit + C_evidence`.

The comparison holds the graph, initial-selection task, legal runs, mandatory event reports, sensor catalogue, precision, timing, and these cost coefficients fixed. If zero-weight mandatory reports are desired, specify zero rather than silently discarding them. Reading the control/stage from a frame adds its actual frame cost. The r-bit lower bound is an information bound, not an assertion that a particular programming language occupies exactly r physical bits.

If the initial selected sheet q₀ may be any of 2^(r+1) labels and is supplied once but unavailable later, charge that initial input. At the final common control, an r+1-bit current-sheet register is necessary and sufficient. For the stated task requiring the pair (current control, selected sheet) after α, the peak is r+2 bits: both controls vᵢ⁰,vᵢ¹ can coexist with every selected-sheet label, giving 2^(r+2) distinct required answers. A current-sheet register plus one pending branch bit attains that peak; release the bit after β. If the output omits the current control, two histories with the same selected sheet x after α and opposite pending bits still require different outputs x and x + e₀ after the identically observed β event. The same r+2 peak lower bound therefore holds for that variant under this sensor catalogue. If q₀ remains externally available, that external storage is counted separately and an r-bit transport register suffices. For a fixed initial label 0, this family does not itself separate preselected-root tracking from post-run all-sheet queries: each transport is translation by (parity(b),b), so the same r bits answer every initial sheet. The cubic example provides a nontrivial stabilizer distinction.

### 3.4. Deadlines and actual witnesses

For an unobserved stage i and an actual previously known branch prefix p, the two compatible witness paths are p followed by hᵢ⁰aᵢ⁰ and p followed by hᵢ¹aᵢ¹. Their observations agree and their α answers differ. If the choice remains unresolved through β, use complete paths hᵢ⁰aᵢ⁰dᵢ⁰ and hᵢ¹aᵢ¹dᵢ¹. All future branch choices may be identical. Their final selected sheets differ by eᵢ + e₀, so later complete observations cannot remove the ambiguity.

The attainable repair is to target a supplied stage-i head and read it before α. Its outcomes 0 and 1 distinguish exactly these two source paths. This must be planned before that deadline. A reading at vᵢ after α could repair only a relaxed task asking for outputs after β; it cannot retroactively make the missed α output correct. After the β merge, no control-only observation in this family can recover bᵢ.

If readings succeed at stages in S and are absent at stages outside S, every compatible branch word is obtained by filling the missing bits arbitrarily. There are exactly 2^(r−|S|) compatible complete source histories and different final answers. A compact evidence figure can retain a two-branch route at each unresolved stage, and a single highlighted route at each resolved stage. This is a DAG denoting all actual source paths; it does not assert which unobserved path physically occurred.

### 3.5. Concrete reader transcript, r = 3

Use coordinate order `(parity,b₁,b₂,b₃)` and initial label `0000`. The physical branch word is 101.

| Phase | Sensor evidence | Traversed edge | Selected-sheet label |
|---|---|---|---|
| stage 1 hidden fork | head 1 reports 1 | h₁¹ | 0000 |
| first α | prior report 1 | a₁¹ | 0100 |
| first β | branch incidence forces d₁¹ | d₁¹ | 1100 |
| stage 2 hidden fork | head 2 reports 0 | h₂⁰ | 1100 |
| second α | prior report 0 | a₂⁰ | 1100 |
| second β | branch incidence forces d₂⁰ | d₂⁰ | 1100 |
| stage 3 hidden fork | head 3 reports 1 | h₃¹ | 1100 |
| third α | prior report 1 | a₃¹ | 1101 |
| third β | branch incidence forces d₃¹ | d₃¹ | 0101 |

Reader: “The first head reading selected the b = 1 branch at stage 1. Following its actual α edge flips b₁. The following β edge must start at the same v₁¹, so it flips parity. The stage 2 reading selects its b = 0 route. Stage 3 selects b = 1. I therefore reach 0101.”

With stage 2 unread, words 101 and 111 have the same received evidence. Their final labels are respectively 0101 and 1111. They are actual source histories. The missing stage-2 head reading before its α gate would have returned 0 or 1. The label 0111 would be spurious: its parity disagrees with its three branch bits and no complete admissible run reaches it from 0000.

For r = 3 and K = 1, use address schedule 1→2→3, three branch reads and two retargets. For K = 3, use three static heads and no retargets. Both use three retained branch bits and receive the same evidence on every motion.

### 3.6. Verified changes under ablation

#### Remove a motion

Delete the b = 1 route at stage j, including its u/v controls and incident edges, from the underlying control graph. The remaining base graph is connected and every remaining edge still has a total bijection. Now bⱼ is forced to 0. An informative stage-j read is unnecessary. The exact bounds become E ≥ r−1, K+R ≥ r−1, M ≥ 2^(r−1), with K = 0 allowed if r = 1 and no informative stages remain. All other stage deadlines remain. This is a strict improvement because the removed motion participated in the earlier two-history obstruction.

#### Remove a physical discrimination

Keep every motion but remove the stage-j head mode, and forbid every other sensor from distinguishing its two branch routes before the relevant deadline. Then no values of E,R,M yield exact tracking. The two stage-j witness paths survive every permitted observation. More memory cannot distinguish identical received histories. An attainable *expanded-catalogue* repair is to restore that local discriminator, or install one binary gate sensor distinguishing aⱼ⁰ from aⱼ¹ at the α event. These are added physical capabilities and must be charged; they are not repairs available within the ablated device class.

#### Remove hidden motion rather than merely making it visible

Forbidding the branch-1 h-edge removes the complete branch-1 route from admissible runs and has the same reduction as the first ablation. Making both hidden fork edges uniquely observed is a different change: all motions remain, but their event observations now reveal bᵢ, so no *additional* branch head is needed. The newly supplied fork event reads must be counted. The retained-information lower bound remains r bits.

#### Merge physical controls or forget incidence

Identifying vᵢ⁰ and vᵢ¹ would permit aᵢ⁰dᵢ¹ and aᵢ¹dᵢ⁰ and changes the legal-motion graph. It is not a free simplification preserving the input. The exact filter must retain their distinct control labels, even though their sensor outputs are equal.

### 3.7. Optional geometric sensor calibration and witness costs

The graph model uses exact finite observation relations. A concrete calibrated realization of a stage head places uᵢ⁰ at local coordinate y = −1 and uᵢ¹ at y = +1. The head returns a scalar with adversarial absolute error at most ε. A sign threshold distinguishes the two controls exactly when ε < 1. At ε = 1 the value 0 is compatible with both, so the guaranteed discrimination is lost; repeated readings do not help against the stipulated adversarial bounded error, because every reading can be 0. A wider physical separation 2d replaces this condition with ε < d. This realizes the sensor capability without assuming that two different locations necessarily have different observations.

For a complete selected-sheet answer q = (q₀,q₁,…,qᵣ), reconstruct its unique candidate branch word by bᵢ = qᵢ. It is reachable exactly when q₀ = XORᵢ qᵢ and every recorded stage-head bit agrees with qᵢ. Its source-history witness is then the 3r-edge list hᵢ^(qᵢ), aᵢ^(qᵢ), dᵢ^(qᵢ), in increasing i. Recovering or checking one witness takes O(r) edge steps, plus the cost of reading or rendering those IDs. A fully explicit list of all compatible source histories requires 3r·2^(r−|S|) edge-ID entries. The product of the stage route alternatives describes the same set in O(r) graph records, with r−|S| explicit binary choices; a viewer must choose a route to recover one actual witness. The visual format does not remove that decoding work.


## 4. Equation/graph transfer with preserved observations and costs

### 4.1 Effective equation-to-table reduction

The stated class is valid with these precise assumptions:

* `P(z,w)` is a polynomial with effectively given algebraic complex coefficients, monic of specified degree `n` in `z`, and polynomial in the single complex control `w`.
* The permitted control roads form a finite compact embedded semialgebraic graph `K⊂C`, given by formulas with real-algebraic coefficients. Each edge has a specified piecewise continuously differentiable semialgebraic parameterization, also over real-algebraic coefficients, on a compact interval with real-algebraic endpoints and breakpoints, with a certified rational speed bound S. Each smooth piece can equivalently be reparameterized onto [0,1] using algebraic coefficients.
* The discriminant in `z` has no zero on `K`.
* A finite protocol specifies legal edge traversals, timing, travel budgets, observations, and their permitted locations. Introducing subdivisions does not enlarge that protocol. Sheet-dependent restrictions are restrictions on legal histories in the full covering, not deletion of lift edges from the covering.

If road arcs intersect in their interiors, first subdivide their arrangement. Turning restrictions, distinguishable parallel traversals, and other history-dependent legal choices belong to the protocol. A change of coordinates must not make physically aliased locations distinguishable.

#### Compactness and computable bounds

Write `P=zⁿ+Σ_{j<n}a_j(w)zʲ`. On compact `K`, compute a finite rational upper bound `M` for all `|a_j(w)|`. Every root satisfies `|z|≤1+M` by the geometric-series root bound. Hence

\[
E=\{(w,z):w\in K,\ P(z,w)=0\}
\]

is compact. Since `P_z` never vanishes on `E`, it has a strictly positive minimum modulus there. `|P_w|` has a finite maximum.

There is also a positive uniform lower bound on the separation of distinct roots over the same control. Otherwise compactness would give `w_k→w`, distinct roots `z_k,z'_k→z`, and

\[
0=\frac{P(z_k,w_k)-P(z'_k,w_k)}{z_k-z'_k}\longrightarrow P_z(z,w),
\]

contradicting regularity. This argument justifies compactness of the distinct-root relation even though its definition initially excludes the diagonal.

Choose rational bounds

\[
0<\delta<\inf|z-z'|,\quad
0<\alpha<\inf_E|P_z|,\quad
\beta>\sup_E|P_w|.
\]

They are effectively computable by enumerating dyadic candidates and applying real-algebraic decision to the corresponding universally quantified inequalities. Replace complex equalities by their real and imaginary parts and moduli by squared norms. Algebraic coefficients have finite exact encodings. Termination follows from the established strict bounds. This gives an effective reduction without asserting a low complexity bound for quantifier elimination. The external effectiveness fact is the real-algebraic decision procedure; see [Basu, §§2.1 and 2.5](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf).

#### Certified local matching

A lifted root along a road satisfies

\[
\frac{dz}{dt}=-\frac{P_w}{P_z}\frac{dw}{dt},\qquad
|z'(t)|\le\frac{\beta S}{\alpha}.
\]

For a smooth parameter interval of algebraic length T, take

\[
J=\max\!\left(1,\left\lfloor\frac{4\beta ST}{\alpha\delta}\right\rfloor+1\right)
\]

equal subintervals. Each lifted root moves strictly less than `δ/4` in one subinterval. If `S=0`, one subinterval suffices. Piecewise differentiability is handled by including its finitely many breakpoints among the vertices.

At each resulting algebraic subdivision parameter, the road value is algebraic. Isolate all `n` roots with rational centers whose error is at most `δ/16`. For a center `c` before a subinterval and the center `c'` of its true continuation afterward,

\[
|c-c'|<\delta/4+2\delta/16=3\delta/8.
\]

For any other afterward root center `d'`, separation of the two afterward roots gives

\[
|c-d'|>\delta-\delta/4-2\delta/16=5\delta/8.
\]

The relation `|c-c'|<δ/2` is therefore exactly the desired sheet bijection. Squared rational distances decide all comparisons exactly. This proves, rather than assumes, that nearest-center matching is sound under this certificate.

The matching stage uses `O(n²J)` rational comparisons over all `J` subintervals. Total cost additionally includes coefficient encoding, root bounds, algebraic decision, the computed number of subdivisions, root isolation at each vertex, bit precision and arithmetic, interpretation tables, physical control reads, retained selections, and witness recovery. It is incorrect to call `O(n²J)` the total bit complexity.

The derivative formula uses holomorphic dependence on scalar complex `w`. For a more general real-algebraic system or several controls, one must replace it with a certified inverse-Jacobian estimate; it does not follow merely by reusing `P_w`.

### 4.2 Exact finite-graph-to-semialgebraic reduction

Start with a finite graph and a bijection of its `n` sheets along each oriented edge. Give every parallel edge its own subdivision vertex. Replace a self-loop by a three-edge cycle with two private new vertices; one new vertex would still leave parallel edges. Extend transport across subdivisions using identities on the new initial edges and the old permutation on the last edge. Preserve the old legal macrotraversals and their budgets. New vertices supply no additional legal stops, choices, sensors, or clock ticks unless they already existed in the protocol.

Let the resulting simple graph have vertex set `V`. Its standard-simplex realization is

\[
X_G=\left\{x\in\mathbb R^V:
x_v\ge0,\ \sum_vx_v=1,\
x_ux_v=0\text{ for nonedges }\{u,v\},\
x_ux_vx_r=0\text{ for distinct }u,v,r
\right\}.
\]

The triple constraints force support size at most two; the pair constraints allow a two-element support precisely on an edge. Thus this is exactly the union of graph vertices and their straight segments.

Construct the lifted graph on vertices `(v,s)`, with the edge joining `(v,s)` to `(u,π_e(s))` above each base edge `e:v→u`. Give it the same simplex equations, now in coordinates `y_(v,s)`. The map

\[
x_v=\sum_{s=1}^ny_{(v,s)}
\]

is polynomial and restricts to the required covering. Along an edge it is an affine bijection. Above a base vertex, every `(v,s)` is incident to exactly one lift of each incident base edge because all edge relations are bijections. It therefore maps each sufficiently small open star homeomorphically to the base star. There are exactly `n` preimages of every base point.

This is an explicit real semialgebraic equation-and-inequality input. It is not a claim that every graph covering is realized by a monic polynomial in one complex root variable over a planar control domain. The number of displayed constraints is finite and explicit: the triple constraints alone number `binom(|V|,3)` in the base and `binom(n|V|,3)` in the lift. That translation cost must be charged if this presentation is used.

Transport the original observation relation and legal protocol through the edge parameterizations. Full exact reads of the new coordinates would supply additional information and are not permitted merely because the equations display those coordinates. Similarly, Euclidean lengths in the simplex are not the original travel metric; preserve the original edge costs or use its explicitly transported metric. The lift-coordinate interpretation of a selected sheet is a display interpretation, not a new sensor that reads the hidden selected lift.

With these carried-over data, source histories, observation transcripts, costs, and continuation answers correspond in both directions. Omitting some of them gives an overapproximation or a different task, not a proved equivalence.

## 5. Comparison on identical information

| Method | Input it receives | What it determines and costs |
|---|---|---|
| Unique path lifting | Complete continuous control path and initial lift | Gives the selected continuation; acquiring and storing that path remain separate. See [Hatcher, Proposition 1.30 and the following paragraph](https://pi.math.cornell.edu/~hatcher/AT/AT..pdf). |
| Monodromy multiplication | Exact ordered loop word with fixed based-loop interpretations | Compose its permutations: O(ℓ) selected-sheet lookups or O(nℓ) direct full-permutation work for length ℓ. A count vector supplies less information than the word. |
| Exact set-valued filtering | The same partial observations and full legal state/transition relation as this report | Computes precisely Post_(a,o)(B). It gets exactly the same possible answers and failures. It must retain controls and guards to avoid spurious concatenations. |
| Exhaustive observation-policy choice | The same physical modes, timing, costs, deadlines, and available memory | Enumerates the same finite policies or transducers and reaches the same optimum. The Bellman recurrence avoids repeating equal subproblems but has no claimed universal complexity advantage. |
| Constructed diagram and reader | The same acquired reports, plus the charged verified edge tables and evidence | Shows the selected strand, source alternatives, necessary next read, and a legal witness for each possible continuation. Reading and drawing these annotations have explicit costs. |

The result ties exact symbolic filtering and exhaustive sensor choice on correctness and optimal cost. Its additional deliverable is a checkable observation deadline and a figure that realizes the justified reading. No empirical speedup in human perception is asserted.

The supplied project references fit this accounting. [Continuation and present-sample naming](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/081a57b/docs/domain-problems/interaction.md) distinguishes present control readings from identified path lifting. [Uncertain finite alignments](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/081a57b/tools/engines/shared_command_views/README.md) retains alternative witnessed maps and separates communication from discovery and interpretation. [Calibrated visible evidence](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/081a57b/tools/engines/raster_evidence/README.md) measures exact inference under a supplied observation relation and charges additional observations relative to the given baseline. Here the missing data occur along motion, and control incidence restricts which alternatives can follow which.

### 5.1 What the supplied interpretation means

The input supplies the meaning of control values, allowed paths, initial selection, reporting deadlines, physical sensor capabilities, precision/error sets, and their costs. Root labels at an initial control are grounded by isolating intervals or disks. The derived relations determine how those labelled roots continue. In the graph realization, the coordinate equations explicitly ground each control and lifted vertex. In the guarded family, sensor positions at y = −1 or +1 with error less than 1 ground the bit report.

The view derives which distinctions are needed, which retained states can be merged, which continuation is justified, and which source paths witness the alternatives. It cannot infer the physical realizability or price of an arbitrary sensor symbol assignment from a permutation table alone. A catalogue claiming that two gates can be separately detected is a supplied physical capability, which the plan uses and charges.

The equation-to-graph reduction is exact when every original legal run maps to a graph run with the same reports and target, and every graph run used in a certificate is realizable with those reports, target, timing, and costs. An abstraction admitting extra path concatenations or observation tuples gives a sound worst-case overapproximation; its negative answer or optimum need not be exact for the original experiment. The explicit polynomial examples use prescribed based paths with proved sheet maps.

### 5.2 Cost ledger

For a design d and an actual observed run, retain the vector

\[
(C_{\rm eq},C_{\rm model},C_{\rm synthesis},C_{\rm install},C_{\rm control},C_{\rm event},C_{\rm retarget},m_{\rm track},m_{\rm evidence},C_{\rm witness},C_{\rm read}).
\]

These entries respectively charge equation certification, finite model construction, policy search, physical installation, current-control measurements, event/branch measurements, retarget operations, retained tracking information, retained evidence, witness recovery, and reader lookups. A scalar optimum requires declared weights. The producer optimizes the declared worst-case read/retarget sum for one installed catalogue; it does not label that sum as the entire physical cost. Installation is enumerated separately. The register search optimizes register count without a read-cost constraint. The delivered joint search imposes both a register bound and a worst-run read/retarget bound in the span-one class. The general finite transducer criterion is §1.4.

For an explicitly supplied n-sheet graph, validating all edge permutations reads O(n|E|) entries. Let d be maximum legal outdegree, L the largest observation span, and Z the largest number of possible emission symbols per edge. Enumerating witnessed interval paths takes at most a geometric sum in dZ through depth L per initial state and mode. With N reachable full physical states, the belief search has at most (H+1)C(2^N−1) nonsink keys for C retained configurations. These are finite upper bounds, not polynomial-time claims.

A fixed transcript's predecessor DAG has at most one vertex for each (checkpoint, full state) and one arrow for each compatible witnessed interval transition. A length-ℓ witness requires ℓ edge checks. Returning every full source history can require exponentially many edge IDs; the DAG and a selected route avoid pretending that output is free. For guarded diamonds, the final r-bit branch word itself recovers its unique 3r-edge witness in O(r) steps. For unrestricted cubic words, a final three-state or six-state tracking statistic does not identify the acquired source word; an evidence log or predecessor structure must be added and counted.

## 6. Delivered producer, checker, view, and reader transcripts

### 6.1 Executables and exact scope

All inference and certificate programs use Python 3.10 or later and the standard library. The generated figures and HTML need no Python packages to view. Regenerating the guarded-stage static image uses Matplotlib. The cubic SVG generator uses the standard library; PNG generation has its stated optional imaging dependency. The offline HTML uses browser JavaScript and no network requests.

| File | Function |
|---|---|
| `producer.py` | Builds exact observation relations, solves the read/retarget minimax problem, and emits every Bellman alternative plus source evidence. |
| `checker.py` | Independently reconstructs source transitions and observation relations, verifies all Bellman equalities and all mode/report alternatives, and checks witnesses and the complete example DAG. It does not import the producer. |
| `trace.py` | Conditions on an actual supplied transcript; returns all possible answers, the first unresolved required checkpoint, a witness for each answer, and the full compatible-path DAG. Its check mode independently enumerates source paths using the checker's semantics. |
| `memory.py` | Exhaustively synthesizes a bounded-register controller for the public-clock, span-one class. It unions compatible beliefs and checks action/update consistency, including physical configuration. Its checker propagates the plant/register product independently of synthesis. |
| `tradeoff.py` | Decides simultaneous register-state and read/retarget cost bounds for span-one modes. Positive checks propagate the raw plant/register/cost product; negative checks rerun the finite search. |
| `equation_checks.py` | Checks integer polynomial identities, rational-angle noise certificates, cubic permutations, and the count-parity qualification. |
| `verify.py` | Recreates finite examples, checks generated optimality certificates, exhausts the stated small sensor partitions, checks sharp family formulas, and rejects corrupted certificates. |
| `Q146-workbench.html` | Reusable cubic and guarded-diamond readers, with alternative valid source histories and explicit observation deadlines. |
| `figures/cubic_switchboard.svg` | Reusable loop tiles, both equal-count orders, all labelled root strands, and an advance selection. |
| `figures/guarded_stage.svg` | Distinct intermediate controls, matching legal routes, aliased gate labels, and the required probe position. |

Negative bounded-memory results are reproduced by the terminating search. `memory.py check` checks positive controllers, not a separate unsatisfiability proof. For the delivered minima, target-count lower bounds and verified controllers independently prove optimality. The general real-algebraic preprocessing in §4 is an effective mathematical reduction with a specified decision subroutine; it is not bundled as a new quantifier-elimination library.

Run from the extracted directory:

```sh
python3 verify.py
python3 equation_checks.py
python3 producer.py solve inputs/diamonds3_mobile.json evidence/rebuilt_mobile.json
python3 checker.py inputs/diamonds3_mobile.json evidence/rebuilt_mobile.json
python3 memory.py minimum inputs/cubic_all.json evidence/rebuilt_cubic_memory.json
python3 memory.py check inputs/cubic_all.json evidence/rebuilt_cubic_memory.json
python3 tradeoff.py decide inputs/diamonds3_mobile.json 8 11 evidence/rebuilt_joint.json
python3 tradeoff.py check inputs/diamonds3_mobile.json evidence/rebuilt_joint.json
python3 trace.py produce inputs/diamonds3_mobile.json inputs/diamonds3_transcript_missing_stage2.json evidence/rebuilt_trace.json
python3 trace.py check inputs/diamonds3_mobile.json inputs/diamonds3_transcript_missing_stage2.json evidence/rebuilt_trace.json
```

Generate a larger family with:

```sh
python3 producer.py family 5 inputs/diamonds5.json
python3 producer.py solve inputs/diamonds5.json evidence/diamonds5.json
python3 checker.py inputs/diamonds5.json evidence/diamonds5.json
```

The finite search terminates for every input in the declared class, subject to ordinary machine resource limits. Larger horizons and coverings can require exponentially more work and storage. The family proofs establish the formulas for every r, beyond the checked instances.

### 6.2 Verified results

The reproducible `verify.py` run accepted 32 generated experiment certificates, checked all 934 sensor partitions for passive blocks of length 1, 2, and 3, and rejected nine deliberate certificate corruptions. The partitions were counted as 5 + 52 + 877; at each length exactly the discrete partition succeeded, using respectively 3, 5, and 7 symbols. The independent checker was also applied to all 57 partitions at lengths 1 and 2. The original source-word enumerator, rather than the belief recurrence, checked the length-three partitions.

The equation checker verified twelve constructed finite-precision failure certificates and 135 strict-bound unwrapping arithmetic cases, as well as the displayed equality witness and exact cubic algebra. These finite checks supplement the proofs.

| Experiment | Optimal charged read/retarget cost | Outcome |
|---|---:|---|
| Three guarded stages, aliased gates, no branch probe | ∞ | Ambiguous at the first α deadline |
| Three guarded stages, one movable branch probe | 11 | Six mandatory gate reads, three branch reads, two retargets |
| Three guarded stages, branch-distinguishing α gates | 6 | Six gate reads; extra installed distinctions are charged separately |
| Three guarded stages, one branch-1 motion removed | 9 | Six gate reads, two branch reads, one retarget |
| Three guarded stages, one branch discrimination unavailable | ∞ | Both routes remain legal; the local catalogue cannot distinguish them |
| Noisy hidden two-step routes | 2 | The cost-one mode has an overlapping gray report; the cost-two mode separates the routes |
| Sheet-guarded two-step source, final answer only | 2 | Both valid paths finally agree; two gate reports are mandatory in this catalogue |
| The same source, answer also due after step one | ∞ | Different intermediate answers receive the same report |

In the sheet-guarded example, the first move either stays or flips the physical driver from 0 to 1. At the second tick, driver 0 permits only a flip and driver 1 permits only a stay. Both complete paths end at sheet 1. Dropping the driver guard falsely permits an unchanged two-step path ending at 0. The input and certificate make this dependence explicit.

A further 20 head-count cases (r = 1 through 5, K = 0 through r) checked the sharp frontier: K = 0 fails, and K ≥ 1 gives total read/retarget cost 4r−K under unit prices, excluding installation. With three static heads the three-stage cost is 9, using no retargets.

The exact persistent-register minima are three states (two bits) for the cubic's advance choice, six states (three bits) for arbitrary post-run root choice, and eight states (three bits) for three guarded stages. These experiments supply a public clock, allow idle in the cubic, and supply no free count archive. `evidence/verification.json` records the executed checks.

Six joint bounds were checked: cubic advance selection succeeds at M = 3, C = 4 and fails at M = 2; cubic all-sheet tracking succeeds at M = 6, C = 4 and fails at M = 5; three guarded stages succeed at M = 8, C = 11 and fail at M = 8, C = 10. The positive controllers are independently checked. The negative joint results reproduce the exhaustive bounded-state search, and the displayed lower bounds also explain these particular failures.

`node check_view_logic.cjs` executes the workbench's actual JavaScript with a minimal DOM and checks nineteen interaction-logic assertions. This checks source-word editing, counts versus endpoint reports, all six cubic permutations, and probe removal. It does not check browser rasterization. The static SVG/PNG figures were visually inspected. The optional Playwright check in `check_view.cjs` requires a working Chromium installation. Browser rasterization was unavailable in the execution environment: its Chromium launcher lacked the browser binary.

### 6.3 Reader transcript: a fresh cubic motion

Choose L before the fresh word βαβ. Place its gold token on the initial L row. The β tile sends it to M. The α tile sends M to R. The final β fixes R, so initial L ends at R. The complete transport is (R,M,L). A later query about initial M follows its distinct strand M → L → L → M and answers M. It does not select the token presently occupying the final M row and reinterpret it as initial M.

For a counts-only experiment, enter αβ and select the single final count report. The alternatives are actual words αβ and βα, giving transports (M,R,L) and (R,L,M). Both endpoint controls and counts agree. Reading the first loop's identity during its traversal, together with the given counts, distinguishes this pair. That mode does not reveal continuously updated counts, which would reveal the chronological increments and change the input information.

### 6.4 Reader transcript: a hidden branch before its observation deadline

Use r = 3, initial sheet 0000, and source branch word 101. Read each bᵢ before α, retain the bit, and follow its matching α and β route. Vectors below have coordinate order (bit 0, bit 1, bit 2, bit 3).

| Tick | Read/edge | Selected sheet |
|---:|---|---|
| 1 | branch read b₁ = 1 | 0000 at u₁¹; no answer due yet |
| 2 | α₁¹ | 0100 |
| 3 | β₁¹ | 1100 |
| 4 | branch read b₂ = 0 | 1100 at u₂⁰; no answer due yet |
| 5 | α₂⁰ | 1100 |
| 6 | β₂⁰ | 1100 |
| 7 | branch read b₃ = 1 | 1100 at u₃¹; no answer due yet |
| 8 | α₃¹ | 1101 |
| 9 | β₃¹ | 0101 |

Remove only the second branch reading. The same received reports permit words 101 and 111. At tick 5 the first answer is at v₂⁰ on sheet 1100, and the second is at v₂¹ on sheet 1110. Their final sheets are 0101 and 1111. Both original edge histories are supplied in `evidence/diamonds3_trace_missing_stage2.json`. Its little-endian integer labels are 10 and 15 for those final vectors.

The plan requires a probe at u₂ during tick 4, before the tick-5 answer, with error less than half the branch-control separation. A probe first attempted after merge cannot determine the erased bit. Restoring that timely reading on a new run is an attainable repair, including its positioning, giving total read/retarget cost 11. The already erased past remains two-valued. The view preserves both witnessed alternatives.

## 7. Resolution status

Every requested control and design comparison is covered by the declared experiment classes, proofs, and artifacts. The unrestricted claims that one universal bad pair refutes every adaptive plan, or that every restricted catalogue admits a repair, are false; their counterexamples and attainable replacements are part of the resolution. The same-information comparison ties exact symbolic filtering and exhaustive sensor choice, while identifying the necessary physical discrimination, its deadline, and the source-grounded view that realizes the answer.
