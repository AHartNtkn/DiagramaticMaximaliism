# Q163 resolved: inspection with evidence preserved across destruction

## Result

Both controls are settled below. A growing class is also settled: independent hidden binary values, native observations described by public XOR circuits, and an irreversible operation that reveals a specified linear reading and destroys the remaining access. The construction derives the record from the circuit and the requested initial fact. It does not receive a sufficient record or a policy as input.

For a fixed destructive reading, there is a necessary and sufficient matrix criterion, a protocol compiler, a certificate checker, a strategy-independent impossibility witness, and an exact minimum for retained information. For the graphical subclass with an XOR sensor on each edge, the criterion becomes connectivity. Spanning trees and terminal paths derive concrete instructions. Full recovery has a minimum-spanning-tree acquisition optimum; on a native tree, arbitrary coordinate tasks have a direct acquisition and retention optimum.

The attached executable uses only Python's standard library. The general results have proofs here; finite exhaustive checks verify the implementation and the controls rather than substitute for those proofs.

## 1. The native contract, before the design

### 1.1 Initial facts and admissible actions

There are n independent initial bits, written x⁰ = (x₀⁰,…,xₙ₋₁⁰) in F₂ⁿ. Every assignment is admissible. Superscript 0 always means the initial value. Once destroyed, a current value is an erasure symbol, not an unknown bit that can still be read.

The public source specification gives a finite, acyclic circuit with these gate laws:

| Gate | Native signal law |
|---|---|
| Input(i) | xᵢ⁰ |
| Zero | 0 |
| Copy(g) | The same signal value as g |
| XOR(g,h) | The sum of those two signal values in F₂ |

Only explicitly listed output gates are probeable. Knowing the circuit topology does not authorize tapping another wire. A Copy gate permits signal fanout within this circuit; it does not supply another independently inspectable initial device.

Before destruction, probing a permitted output flashes its bit without changing any initial bit. A later probe replaces the flash. Repeating a probe is legal but gives the same value. The circuit does not supply a chosen set of observations, a spanning tree, record coefficients, or a readback rule.

One declared destructive action j returns Bⱼx⁰. Its transition then deletes the hidden bits and disables every probe. The result Bⱼx⁰ remains readable. The implementation accepts Bⱼ as the contract of this primitive; it does not derive that primitive from unauthorized internal taps. In the panel subclass Bⱼ is exactly one coordinate projection.

There are no copies, resets, undo operations, secondary readers of the old state, or extra observations during destruction. The observations at each stage are exactly these:

| Stage | Visible information | Permitted source actions |
|---|---|---|
| Before a probe | Public topology, stable IDs, current permitted record | Choose a listed probe, or perform the declared release |
| During a probe | Its one-bit flash, with its gate ID | Copy or XOR that observed bit into permitted record cells |
| After a probe | The retained cells and public topology | Continue probing while live |
| During release | Only the specified Bⱼx⁰ | No additional tap or intermediate peek |
| After release | Bⱼx⁰, public IDs, retained record | Read, compute, and answer; no native remeasurement |

The main fixed-release task requires readback **after this release**. Its optimum is conditional on crossing that boundary. A task already answerable before release could be answered earlier if the application permits stopping there; the fixed-release cost statement does not charge such an optional operation as necessary.

### 1.2 Tasks and timing

The requested original fact is Tx⁰ for a specified binary matrix T. A later question q may select one of finitely many T_q. If q is not known until after destruction, one frozen record must support every permitted q. Stack the rows of all T_q into T_* to specify that requirement. Repeated rows do not add independent requirements.

An anchor or action selected before observations is public information, not a measurement of x⁰. The reader knows the public contract, the task or declared family of later tasks, every currently visible reading, and the information actually retained. No decisions may use an unrecorded earlier flash after a handoff to a fresh reader.

### 1.3 Records, costs, and redraws

The designer may install a public record template, copy observed bits, and XOR observed bits into binary cells. Cells may be overwritten; overwritten values are unavailable unless another charged record preserves them. A record states its source run, initial epoch, and the native expression or justified XOR of expressions that its bit denotes.

Count separately:

1. Public preparation: reading the circuit or graph, compiling the policy, printing labels and instructions, and laying out the diagram.
2. Native acquisition: each probe, each release and its output width, and any explicitly added snapshot or copy.
3. Retention at the destructive boundary: the number of source-dependent record configurations. k binary cells have 2ᵏ configurations.
4. Transient observation and graphical updates: one flashed bit, initialization writes, and every scheduled XOR update.
5. Readback and checking: the required XORs, incidence checks, certificate checks, and output cells.

Every persistent distinction counts toward retention: written values, mental memory, selected positions, surviving action labels, branch state, variable record shapes and timings if timing is readable. Fixed instructions and fixed labels are preparation costs; they do not distinguish different initial assignments. The compiled schedules do not depend on observed values, so their indices do not create an uncharged information channel.

The quantity optimized below is retained **data** at the boundary, beyond the specified native release result. The circuit, labels, public instruction size, temporary flash, output, and update work are reported separately. A full audit history is additional retention.

Lawful redraws may move labelled panels, bend wires, and change drawing order while preserving the declared vertex IDs, gate IDs, and incidence. A crossing is not a junction unless the source declares a junction. Extra wire bends are not new input bits. An unannounced permutation of the identities needed by a named task is a change of access, not a harmless redraw.

## 2. First control: two panels

Write the initial bits as (ℓ,r). Before opening, all four assignments have the same exterior. Opening L returns ℓ and destroys r; opening R returns r and destroys ℓ. A subsequent attempt cannot recover the erased value.

For the ordered-pair task, any deterministic inspection either stops while all four assignments remain possible, fails to terminate, or makes a first opening independent of (ℓ,r). If it opens L and observes b, the exact possible initial assignments are

{(b,0),(b,1)}.

If it opens R, they are {(0,b),(1,b)}. Recording the exterior, a blank panel, or a handle pointing to the erased value adds no distinction. Consequently the ordered pair is impossible. One chosen coordinate is recoverable, and a function of the pair is recoverable exactly when it is a function of one coordinate alone, including constant functions. Fixing a randomized strategy's random choices gives the same obstruction to an all-outcome guarantee.

Nevertheless every two distinct initial assignments differ in some coordinate, and opening that coordinate distinguishes them. Thus

∀x≠y ∃ an experiment distinguishing x,y

does not imply

∃ one inspection policy ∀x that recovers x.

### 2.1 Parity acquisition is a changed native operation

Add a primitive that, while both panels are intact, obtains the initial parity p = ℓ ⊕ r and displays it as a persistent bit. This is an additional observation, not a graphical interpretation of the unread exterior.

The derived protocol is:

1. Invoke that primitive and retain p, labelled as the initial parity.
2. Open the already chosen side.
3. If L displays b, return (b,b⊕p). If R displays b, return (b⊕p,b).

A fresh reader checks that the proposed pair matches the opened coordinate and has XOR p. Those two equations have exactly one solution. Charge one parity acquisition, one retained bit, and one panel opening. The parity operation's acquisition cost remains necessary even if its bit is encoded in another permissible way.

One binary persistent distinction beyond the displayed panel bit is necessary: a fixed opening result has two compatible original pairs. This is **not** a claim that a separately written token is always necessary. After a transient parity observation, the policy “open L when p=0, otherwise open R” encodes p in the surviving side identity. That side choice is the retained bit. Fixing the side before observation makes an explicit one-bit record necessary if no other memory is available.

Under the original contract, neither opening acquires parity before erasure. Extra memory alone cannot repair missing acquisition.

## 3. Second control: initial selector and later reader choice

Let the initial selector s, left bit ℓ, and right bit r be independent. The original task is the fixed function

f(s,ℓ,r) = ℓ if s=0, and r if s=1.

Reading the selector reveals s without changing either panel. Opening a panel erases the other panel and the selector.

### 3.1 Read the selector first

Read s, open side s, and return the displayed bit. This succeeds on every initial triple with two native observations. The opened side can preserve which route was followed; a separate written route bit is unnecessary for computing the value. If an independently inspectable execution certificate is wanted, retain the selector reading or a trusted execution record that links it to the chosen side. Its provenance must be accounted for.

### 3.2 Open before reading the selector

Suppose L is opened and displays b. Choose the erased selector s=1. The erased right bit could have been either 0 or 1. Both possible requested answers remain compatible with exactly this view. The argument for R is symmetric. Hence no branch warrants a particular value of f.

A parity record alone does not repair an unread, erased selector: if ℓ≠r, knowing both panel values still does not identify which one the original s requested. Reading s before opening is the direct repair.

### 3.3 The reader chooses the wanted side only after opening

Now q is a new reader choice after the first opening, rather than the original selector s. The task must succeed for either late choice. The first opening by itself can answer the opened side; choosing the other side defeats it. Reading and retaining s does not supply that missing value.

An acquired and retained panel parity does repair this task: preserve p before opening, then use the two-panel readback for whichever q is requested afterward. Making the first opening non-erasing also works: after q is announced, read the requested still-available value. The query event must occur immediately after the first opening in this comparison; the supplied finite game enforces that timing.

If the specified repair is instead a native undo that restores the complete pre-opening state, the late-question protocol is: open once, receive q, undo, then open q. This costs at most two openings and one undo, and needs no old panel bit retained across the undo. For recovery of the entire original pair, open L, retain its bit, undo, then open R; this costs the same three native actions and one retained bit. A claimed undo that restores only the visible exterior is insufficient.

| Proposed change | Original-selector task | Arbitrary late side |
|---|---|---|
| Read selector first | Sufficient; two native observations total | Insufficient |
| Acquire and retain panel parity, leave selector unread | Insufficient in general | Sufficient; parity plus one opening |
| Retain a selector value that was never observed | Not a lawful information acquisition | Does not supply the other panel value |
| Non-erasing panel access | Sufficient if selector is also read or remains readable | Sufficient; at most two panel readings |
| Exact copy of the complete initial state | Sufficient with appropriate selector/value readings | Sufficient with another panel reading |
| Record unread exterior or an erased-value handle | Insufficient | Insufficient |

The selector task is not a fixed linear map of (s,ℓ,r). The linear theorem below must not be used to conclude that adapting the opening after reading s is useless.

## 4. The finite baseline, including termination and memory

For a general finite contract, let I be the initial states and S the current native states. A belief K is a set of pairs (i,s). The initial coordinate is retained because the task concerns i even when actions change s. A native transition relation includes the chosen action, every allowed observation before/during/after it, and the resulting state. If decisions are permitted during an action, split it into the corresponding stages.

For an action a and received observation o, update exactly by

K[a,o] = {(i,s′) : (i,s)∈K and s --a,o--> s′}.

An action must be legal at every compatible current state unless legality itself is explicitly observable. A terminal belief admits one answer and witness valid for every possible initial state in it. For a plain function task, this means the function is constant on the projection of K to I.

For guaranteed finite termination on every allowed outcome, compute the least fixed point:

W₀ = {terminal beliefs},

Wₖ₊₁ = Wₖ ∪ {K : some legal a has K[a,o]∈Wₖ for every possible o}.

Declared environment choices, including later questions, have universal successors. A winning instruction chooses an action that lowers the least k. A belief outside the fixed point has, for every legal action, a possible successor still outside. These successors defeat every strategy by forcing either an unwarranted stop or nontermination. Finite branching and finite initial states ensure that consistent arbitrarily long bad prefixes have an actual infinite realization when that is the failure. A greatest safety fixed point would not prove termination.

This is a perfect-recall baseline. Adding a small physical record field to S does not prevent the designer's strategy from remembering its entire belief history. To claim a bounded-memory or fresh-reader protocol, either store an explicit encoding of that belief and charge it, or verify a finite controller whose actions and updates depend only on its charged state and presently permitted observations. Our linear protocol does the latter directly with fixed schedules and binary accumulators.

The control implementation constructs the reachable initial/current beliefs, computes the least fixed point, and exports winning ranks plus a losing successor for every action at every losing belief. It is not an argument based on two sources agreeing under a selected poor strategy.

## 5. Deriving a reusable record from a circuit

### 5.1 Derive observable equations

Assign a row c(g)∈F₂ⁿ to each native gate:

c(Input(i))=eᵢ; c(Zero)=0;

c(Copy(g))=c(g); c(XOR(g,h))=c(g)+c(h).

Induction over the acyclic gate order proves that every permitted signal is c(g)x⁰. In particular a copied signal is the same linear fact, and XORing the same input twice cancels it. Stack the rows of the permitted probes into A. This compilation uses the native composition laws, not an enumeration of the 2ⁿ initial assignments.

Fix one destructive reading B and one requested linear task T. Let U be the row span of [A;B]. All matrix operations below are over F₂.

### 5.2 Exact obtainability theorem

The following are equivalent:

1. Some lawful protocol, with arbitrary adaptive probe choices and arbitrary retained computation, always recovers Tx⁰ after the fixed release.
2. ker A ∩ ker B ⊆ ker T.
3. row(T) ⊆ row([A;B]).

**Necessity.** If (2) fails, choose h with Ah=0, Bh=0 and Th≠0. The initial states x and x+h agree on every permitted probe, not just the probes selected by one tentative strategy. By induction on the reader's observations they induce the same choices, updates, marks and stopping decision. They also agree on the release result. Their required answers differ. A nonterminating policy already fails the task. This defeats every adaptive and nonlinear strategy.

**Linear-algebra equivalence.** If a target row t lies outside row([A;B]), there is a linear functional on F₂ⁿ that is zero on that row span and one on t: extend a basis of the span by t, prescribe those values, and extend to a basis of F₂ⁿ. Every such functional is dot product with some h. This gives Ah=Bh=0 and th=1. The reverse implication follows by multiplying a row-span expression by h.

**Sufficiency and construction.** Find rows R and coefficient matrices L,C,D such that

R=LA, and T=CR+DB.

Probe every sensor used by L. Maintain r=LAx⁰ in binary record cells. After release b=Bx⁰, return Cr+Db. The two displayed matrix equalities certify every returned coordinate. The public checker recomputes A from the circuit, checks that only legal sensor IDs are used, and checks the equalities.

For a menu of possible release maps Bⱼ and fixed linear T, allowing the designer to choose j adaptively does not enlarge existence: some j must satisfy the criterion. To see the failure case, follow a proposed policy on x=0. If it selects j, choose that j's obstruction h. All pre-release observations and choices stay identical on h, and Bⱼh=0. There need not be one pair of states defeating every j; a strategy-dependent pair is enough.

### 5.3 Minimum retained information

Assume the criterion holds. The exact minimum, among arbitrary records including nonlinear ones, is

d = rank([T;B]) − rank(B)

binary distinctions, meaning at least 2ᵈ possible record states.

**Lower bound.** Fix an attainable release value b. On the affine set {x:Bx=b}, the target Tx has 2ᵈ possible values. Indeed its variation is T(ker B), whose dimension is rank([T;B])−rank(B), by rank-nullity. Two different target values in that set require different retained records. This lower bound already allows arbitrary record functions and arbitrary prior computation.

**Attainment.** Select d target rows t₁,…,t_d independent modulo row(B) and spanning the image of row(T) in that quotient. Express each tᵢ=aᵢ+bᵢ with aᵢ∈row(A) and bᵢ∈row(B). Use aᵢ as record row i. These d rows, together with B, span T. The displayed construction therefore attains the lower bound.

It can stream the observations. Initialize d cells to zero. For each used sensor aⱼ, read its one-bit flash and XOR it into exactly those cells whose Lᵢⱼ equals one. The schedule is fixed by the public source. Discard the flash, then continue. This uses d retained data bits and at most one temporary flashed bit. It may perform many acquisition steps and record updates for one eventual retained bit.

The general compiler minimizes this boundary retention, not arbitrary sensor acquisition cost. Finding a low-cost expression in a supplied sensor menu is a separate objective. Section 6 supplies exact acquisition optima for the declared graph cases, including an explicitly exponential exact solver for general terminal sets.

### 5.4 What remains answerable, and an attainable repair

If all available readings have been obtained, let M=[A;B] and let z=Mx⁰. The exact compatible-source set is x̂+ker M for any solution Mx̂=z. Its size is 2^(n−rank M). A function g of the initial state is recoverable exactly when it is constant on every such affine set. The recoverable linear facts are exactly row(M).

The remaining possible target values form

Tx̂ + T(ker M).

Their number is 2ᵉ, where e=rank([M;T])−rank(M). This gives a precise partial answer, not an unsupported guess at Tx⁰.

If an application can add native pre-destruction sensors, e independent target rows modulo row(M) are sufficient to repair this fixed task. Explicitly add those XOR ports, acquire their bits while x⁰ still exists, and retain the resulting information. Fewer than e additional binary observations cannot distinguish all 2ᵉ target possibilities on an old M-fiber. This is an exact information lower bound on that repair. Installing those ports is an access change and has its own construction cost; drawing their intended equations does not install them. More storage of the existing observations cannot remove the obstruction.

## 6. The graphical family: parity edges and destructive opening

### 6.1 Native graph description

Input a finite graph G=(V,E). Vertex v is a named sealed panel with independent bit xᵥ⁰. Each listed edge uv is a native sensor for xᵤ⁰⊕xᵥ⁰. The graph, input labels, and any positive edge acquisition costs are public. Opening a committed anchor a reveals xₐ⁰, destroys every other bit, and disables the edge sensors.

The graph supplies no spanning tree and no chosen record. The gate compiler derives each edge row eᵤ+eᵥ. The designer must choose what to acquire and what to retain.

### 6.2 Connectivity theorem

For retained raw edge equations on F⊆E, a requested coordinate x_q⁰ is recoverable exactly when q is connected to a in (V,F).

**Readback.** On any retained path a=v₀,…,v_k=q,

x_q⁰ = xₐ⁰ ⊕ ⨁ᵢ₌₁ᵏ (xᵥᵢ₋₁⁰ ⊕ xᵥᵢ⁰).

Every interior vertex contributes its bit twice and cancels.

**Obstruction.** If q lies in a different equivalence class C for connection by paths in (V,F), flip every bit in that entire class. Each retained edge has either both endpoints flipped or neither. Its parity and the anchor value stay fixed, while x_q⁰ changes.

To cover adaptive acquisition, take a complete successful branch and let F be every edge it measured. If F fails the connectivity requirement, the same flip preserves every answer on that branch. Inductively it preserves every later choice too. Thus every successful branch must acquire a connecting set; adaptivity does not avoid the requirement.

Acquired edges and retained edges are different. A protocol may acquire a connecting set and later discard a necessary parity. For arbitrary compressed records r(x), the exact fresh-reader condition is that equal (r(x),xₐ) imply equal requested values. The retained-edge connectivity statement applies specifically to records of raw edge equations. Section 5 gives the efficient general linear check.

### 6.3 Full recovery and exact costs

All n initial bits are recoverable after one opening if and only if G is connected. Derive any spanning tree, record its n−1 edge bits, open a, and propagate values along its paths.

Every successful branch acquires a connected edge set, hence at least n−1 distinct edges. The retention theorem gives n−1 necessary binary distinctions. A tree attains both bounds: n−1 parity acquisitions, n−1 retained bits, and one opening. This scales to every n; the source-state count 2ⁿ is never enumerated by the constructor.

With positive edge costs w_e, derive a minimum spanning tree. Every successful branch's acquired graph has a spanning tree of no larger cost, so the minimum spanning tree is a lower bound on that branch. It also gives an attaining protocol. Therefore adaptivity cannot lower the worst-case weighted acquisition cost for full recovery. The implementation uses Kruskal's construction and independently checks small weighted cases by edge-subset enumeration.

### 6.4 One target, several targets, and compressed marks

For a fixed requested q≠a, record one path parity

z_q = ⨁_{e∈P(a,q)} p_e = xₐ⁰⊕x_q⁰.

After opening a, return xₐ⁰⊕z_q. The minimum retention is one bit. The minimum unit-cost acquisition is the shortest path length, because every successful acquired graph has an a-to-q path. If q=a, both quantities are zero.

For a set Q of possible coordinate questions announced only after opening, use one path-parity accumulator for each q∈Q\{a}. The exact boundary retention is |Q\{a}| bits. A single sensor reading can update multiple accumulators; its acquisition is charged once, each accumulator update is charged separately.

The exact minimum weighted acquisition is

min { Σ_{e∈F} w_e : every q∈Q is connected to a in (V,F) }.

Positive weights permit an attaining tree. This is a lower bound on every adaptive branch by the same flip argument. On a native tree, F is exactly the union of the unique a-to-q paths. On general graphs it is a terminal-connection optimization; a breadth-first spanning tree is not claimed optimal for several targets. `graph_method.py` implements a direct native-tree construction, a minimum spanning tree for full recovery, and exhaustive edge-subset optimization for the remaining general case. Only the last case has that exponential search.

These acquisition and boundary-retention optima can be attained together: read the chosen edges once in a fixed order and XOR each reading into the target-path accumulators that use it. Peak data storage is the retained cells plus one temporary flash. The number of graphical updates can be larger than the number of native acquisitions. No optimum for every combined price on update work is claimed.

For clarity, the supplied accumulator runner charges k zero-initializations and Σᵢⱼ Lᵢⱼ bit updates, in addition to its sensor readings and release. A raw tree record therefore uses 2(n−1) cell writes in that runner. Direct assignment into each fresh tree cell could remove the initializations, but write optimality is not claimed for the implementation. A path witness is checked by visiting its edges and cancelling the interior endpoints. Reconstructing an entire tree by propagation needs n−1 XORs; the general matrix decoder instead evaluates its explicit coefficient rows. Public source parsing, tree selection, matrix elimination, label printing and those readback operations are preparation/computation costs, not free native observations.

## 7. Choice timing changes the required design

The order of quantifiers is part of the native task.

| Timing | Required fixed-linear-task condition |
|---|---|
| Designer selects a release | Some j has row(T)⊆row([A;Bⱼ]) |
| Reader commits to j before preservation | That condition for every allowed j; the record may depend on the announced j |
| Question q arrives before preservation and release selection | For every q, some j has row(T_q)⊆row([A;Bⱼ]) |
| Question q arrives after destruction | One selected j must support the stacked T_* |
| Reader chooses j after the record is frozen | The same record must work with every allowed Bⱼ |

For the last row, separate per-j minimum-retention formulas do not prove a common minimum. Retaining a basis of row(A) proves feasibility when every j passes the obtainability condition, but may retain more than necessary. The next graph theorem supplies an exact result for a substantial such case.

**Late-anchor theorem.** Fix a wanted vertex t in a connected n-vertex graph. First perform edge-parity observations and freeze all retained information. An adversary then chooses any anchor r∈V. The only subsequent source observation is x_r⁰. Recovering x_t⁰ requires and is achieved by n−1 retained bits.

**Proof.** Every pre-opening transcript and record is invariant under complementing every bit. Suppose two different complement classes receive the same record. Choose representatives x and y, complementing y if necessary, with x_t≠y_t. Since their classes differ, they are not complements; some r has x_r=y_r. That late anchor yields identical final evidence with different wanted values. The record must therefore distinguish all 2^(n−1) complement classes. A tree's n−1 parities do so and decode from any anchor.

If late anchors range over a nonempty set R, the exact minimum is |R\{t}| and an attaining record gives x_t⁰⊕x_r⁰ for each r≠t. For the lower bound fix x_t=0 and all coordinates outside R\{t}, vary those |R\{t}| coordinates, and apply the same global-complement argument to two alleged equal-record assignments. Some allowed anchor where they differ produces the contradiction. Acquisition is the same minimum connecting-tree problem for terminals {t}∪R.

The freeze clause matters. If the reader may probe edges after r is announced, a newly acquired r-to-t path parity suffices with one retained bit. If the designer may choose r favorably, opening t requires no parity. These are different contracts.

## 8. Independent instances, reversals, and a fresh-reader trace

### 8.1 A five-panel source with a cycle

Specify the native ports independently as

AB, BC, AC, BD, DE,

with all acquisition weights one. The anchor is A, and the question may name any panel after opening. The construction chooses the tree AB, BC, BD, DE. AC is an unused native port; its parity is already implied by AB and BC.

On a fresh allowed assignment, the actual probe flashes are:

| Native reading | Retained original fact |
|---|---|
| AB returns 1 | x_A⁰⊕x_B⁰=1 |
| BC returns 1 | x_B⁰⊕x_C⁰=1 |
| BD returns 1 | x_B⁰⊕x_D⁰=1 |
| DE returns 0 | x_D⁰⊕x_E⁰=0 |

Now open A. Its display is 1; B,C,D,E are erased and every edge probe is disabled. Hand the result and four labelled marks to a fresh reader. The reader now chooses E and computes

x_E⁰ = 1 ⊕ p_AB ⊕ p_BD ⊕ p_DE

= 1 ⊕ 1 ⊕ 1 ⊕ 0 = 1.

The full reconstructed original vector is (1,0,1,1,1). The decoder receives only the record and the released bit; it has no original-state argument. The witness for E is the public path A–B–D–E together with the three recorded equations. The paths for the other vertices yield the remaining coordinates.

See [Q163-inspection.svg](Q163-inspection.svg) for the initial view, recorded view, erased view, and readback. [Q163-inspection.html](Q163-inspection.html) provides the step-by-step graphical demonstration. Its hidden state is part of an executable mathematical model, not a security claim against inspecting the program itself.

[Q163-controls.svg](Q163-controls.svg) gives the before/after views for both small controls and distinguishes the initial selector from a later reader choice.

### 8.2 Equal record sizes, different answerability

On that very same native graph, retaining AB, BC, AC, DE uses four bit cells but fails. AB⊕BC⊕AC=0, so only three independent equations survive. The anchor adds a fourth independent bit, leaving the simultaneous flip of D and E unresolved. Initial assignments 00000 and 00011, written in vertex order A through E, agree on this record and the anchor.

Replacing AC with BD repairs the record at the same acquisition count and same number of cells. The available native BD probe distinguishes those two assignments. Therefore the bad record is a defeated design, not a native impossibility certificate. `cycle_bad_record.analysis.json` makes that distinction explicit.

### 8.3 A native impossibility, not a poor design

Specify four panels and only the ports AB and CD. Whatever an adaptive strategy probes, those parities are invariant under complementing either entire pair. Whichever one panel it finally opens, complement the other pair. Every earlier observation and the final opening are unchanged, while the original vector changes.

With A fixed, 0000 and 0011 are explicit indistinguishable sources. All permitted observations together determine x_A⁰, x_B⁰ and x_C⁰⊕x_D⁰. They leave exactly two possible initial vectors. This is the strongest possible original-state guarantee.

More generally, c equivalence classes under path connectivity in the native graph leave exactly 2^(c−1) assignments compatible with all parity probes and one opening. All within-class relative parities and all values in the anchor's class are determined. A function is answerable exactly when it is invariant under flipping any entire class that does not include the anchor. A spanning forest and one anchor attain this guarantee with n−c parity reads.

An attainable repair adds c−1 actual parity sensors joining different connectivity classes into one, then measures them before destruction. Alternatively change the release to reveal one anchor per class, or supply c−1 exact initial-state copies and open an anchor in each class. Each repair acquires c−1 missing absolute-orientation bits. Additional retention of the old sensors alone does not help.

### 8.4 A circuit instance that is not an edge graph

Specify four independent input bits and these public computations:

u = x₀⁰⊕x₁⁰;

v = x₁⁰⊕x₂⁰;

w = Copy((u⊕v)⊕x₃⁰).

Only u,v,w are probeable; x₀ is the destructive release. Gate compilation derives rows (1,1,0,0), (0,1,1,0), and (1,0,1,1). The third native probe is a three-input parity, not an edge equation. For the full task the derived record is (u,v,w), and

x₁⁰=x₀⁰⊕u,

x₂⁰=x₀⁰⊕u⊕v,

x₃⁰=u⊕v⊕w.

Three retained bits are necessary and sufficient. If only x₃⁰ is required after release, accumulate the single bit u⊕v⊕w. It takes three native acquisitions but one retained bit. The extra Copy node changes no signal value. This instance tests the compositional compiler beyond the graph theorem.

### 8.5 Changes that reverse the decision

On the five-panel source, change the requested fact to x_A⁰. The derived instruction is to open A immediately, with no parity acquisition and no retained parity bit. Change it to x_E⁰ with the same committed anchor: acquire AB,BD,DE but compress them into one bit. Allow either C or E to be requested later: acquire the union AB,BC,BD,DE and retain two path parities. Request every coordinate later: retain four independent bits.

Alternatively change the opening law so that it does not erase other panels. Directly reading the requested panels then suffices, without parity preservation before the first opening. If all values are needed, n direct reads suffice. With a late single question and continuing access, the wanted panel can be read after the question. The finite controls verify this law change separately.

By contrast, move the same labelled panels, reroute AC, or rename vertices by a declared bijection and transport the incidences and task. Paths, ranks, information requirements and optimum costs are unchanged. Different equal-cost trees can be equally valid; uniqueness of the chosen drawing is not required.

## 9. Safe discarding and checking historical claims

A retained mark p_AB denotes x_A⁰⊕x_B⁰ even when current B is erased. Its original epoch and named endpoints are part of the public interpretation. It does not become the XOR of two current displays. A preserved pointer to B without any previously observed value adds no such equation.

For a linear record R and a fixed remaining release B, first require the compression itself to be lawful: R′=HR for a public matrix H, so its values can be calculated from the existing record. Such a deletion or compression is safe exactly when

row(T) ⊆ row([R′;B]).

If it fails, a kernel difference h gives two initial assignments with the same remaining evidence and different wanted values. For arbitrary records the exact condition is constancy of the wanted function on each remaining-evidence fiber. With more native actions still available, discarding is safe for existence only if the resulting merged belief still admits a winning continuation; terminal-answer sufficiency alone need not capture that earlier decision.

For example AC can be omitted from the successful five-panel tree record. BD cannot be omitted when E may be asked. If only E is wanted, AB,BD,DE can be replaced by their XOR; BC can be discarded. If arbitrary later questions remain allowed, that last compression is insufficient.

The witness checker has two distinct obligations:

1. **Derivation:** Reconstruct sensor expressions from the native circuit. Check each retained equation's coefficients, the lawful acquisition schedule, and the readback equation T=CR+DB. For a path witness, check incidence and cancellation of interior vertices.
2. **Historical evidence:** Establish that the recorded bits came from this source before destruction and were faithfully updated.

The first is an ordinary check over public data and retained values. The second is supplied by the native observation and faithful recording contract, or by a separately installed authenticated imprint/log if adversarial alteration is in scope. A later reader cannot authenticate an arbitrarily editable pencil value by remeasuring a value that no longer exists. No purely algebraic certificate can remove that limitation.

The executable rejects false provenance equations, unlawful taps, incorrect decoder equations, mismatched device contracts, inconsistent recorded update histories, and observation histories with no lawful initial assignment. It does not claim to detect a coherently fabricated historical measurement after erasure. Full audit traces used for explanation are explicitly additional records; the minimum-memory runtime does not retain them.

## 10. Comparison under the same access and cost rules

| Method | What it can guarantee | Charged resources and limits |
|---|---|---|
| Adaptive tree reading a fixed, unchanged n-bit source | Read every required coordinate | Up to n direct observations; this assumes continued access that destructive panels lack |
| Original destructive panels, record every observation | One chosen coordinate for two panels | One useful bit; later erasure symbols and exterior records add no information |
| Graph source, record every permitted edge observation | Full recovery iff connected; otherwise the quotient by flips of entire connectivity classes | m probes, m raw stored bits, one opening; a forest removes redundant parity values |
| Derived tree record, all coordinates | Every initial coordinate iff connected | n−1 probes, n−1 retained bits, one opening; minimum spanning tree for weighted reads |
| Derived terminal-path records | Every declared late coordinate question | Optimal connecting acquisitions and |Q\{a}| retained bits; update work charged separately |
| Full native snapshot, if actually available | All initial bits | Snapshot acquisition with n-bit output; retaining that full output costs n bits, or n−1 if a later fixed anchor supplies the omitted coordinate |
| Fresh independent samples | Facts about those new samples | They need not equal the initial source and do not recover its erased values |
| Exact initial-state copies, if natively available | Different destructive experiments on the same initial assignment | Charge each copy and each observation; for n unrelated panels, n−1 copies plus n openings recover the vector |
| Ordinary symbolic computation under the same probes | Exactly the same matrix/path readbacks | Same acquisition and retention requirements; no graphical information advantage is asserted |
| Explicit symbolic input x⁰ | Compute Tx⁰ directly | This supplies a different access contract from unread sealed bits |

For a graph with c equivalence classes under path connectivity, one may first measure a spanning forest on the original device, make c−1 exact copies before any destruction, and open one anchor in each class on distinct devices. This uses n−c parity reads, c openings, and c−1 copies. The archived parity information and accumulated anchor results must also be counted. A copy cost κ contributes (c−1)κ in addition to reading and retention. A snapshot is likewise not a free observation merely because it is one API call.

If the snapshot is itself the permanent destructive output B=I, as in the `snapshot_law` fixture, the theorem gives zero auxiliary retained bits. Its n native output bits are still acquired and remain visible. This differs from a transient pre-release snapshot whose output must be copied into a separate surviving record.

These comparisons separate existence, boundary-memory optimality, and acquisition optimality. The general linear compiler proves the first two. The graph construction additionally proves the stated acquisition optima. No assertion about human attention or learning speed follows from these mathematical results.

## 11. Construction and reproduction

All programs require Python 3.10 or later and only its standard library. From the extracted directory:

```bash
python3 q163.py --selftest
python3 graph_method.py --selftest
python3 q163.py --demo examples
python3 graph_method.py --demo graph_examples
python3 build_figures.py
python3 q163.py --solve examples/cycle_5.input.json derived.json
python3 q163.py --check examples/cycle_5.input.json derived.json
python3 q163.py --check-trace examples/cycle_5.input.json derived.json examples/cycle_5.trace.json
python3 q163.py --solve examples/disconnected_4.input.json obstruction.json
python3 q163.py --check examples/disconnected_4.input.json obstruction.json
```

`q163.py` takes a native input-gate DAG, permitted probe IDs, a fixed release map, and requested target rows. It derives every sensor row. On success it outputs the acquired sensor indices, retained linear facts, accumulator updates and decoder coefficients. On failure it outputs a nonzero h with Ah=Bh=0 and Th≠0. The checker independently verifies these equalities against the source specification.

`graph_method.py` takes vertices, weighted native edges, the early committed anchor, and possible later requested coordinates. It derives a minimum spanning tree, a union of native-tree paths, or an exact optimum from general edge-subset enumeration, as applicable. It then constructs and checks the concrete linear record. Its graph inputs do not supply a chosen sufficient tree.

`NativeDevice` exposes only permitted probes and one release; the release deletes its private initial assignment. The execution function checks that the device has the declared contract. `decode` has no initial-state or device argument. The demonstration's complete assignment is supplied only to the simulator and independent verifier. Instrumented trace histories are separate from the fresh reader's minimum record.

The saved verification reports give exact test counts and results. The matrix implementation was compared with explicit observation fibers, rather than merely with another invocation of its rank predicate. All undirected labelled graphs through five vertices were checked across every anchor and every initial assignment for the constructed feasible protocols. The graph cost optimizer was separately checked against all acquired-edge subsets on the four-vertex weighted test family. Corrupt certificates and unlawful access are rejected. Tests of finite sizes do not assert the theorems for arbitrary n; Sections 5–7 do.

The executed `verify_all.py` run passed these checks:

| Check | Count |
|---|---:|
| Independent observation-fiber comparisons | 3,542 |
| Additional arbitrary-release comparisons | 270 |
| Undirected graphs through five vertices | 1,099 |
| Graph/anchor combinations | 5,405 |
| Complete initial-assignment executions in the matrix suite | 146,985 |
| Additional graph-fixture executions | 130 |
| Weighted graph/task acquisition optima | 1,024 |
| Late-anchor conflicting complement-class pairs | 651 |
| Corrupt certificates, contradictory traces or unlawful operations rejected | 11 |
| Immediate late-query timing checks | 2 |
| Generated fixture certificates checked | 9 |
| Generated fixture traces checked | 7 |

The full report is [verification.json](verification.json). The late-anchor pair checks test its lower-bound argument; the current executable protocol interface compiles a fixed release, while Section 7 proves the common-record result for an adversarial late anchor.

The source matrices use integer masks: bit i is the coefficient of xᵢ⁰. Thus mask 24 on five vertices flips D and E, and mask 12 on four vertices flips C and D. Binary strings printed in this report instead list vertex values in A,B,C,… order. These two conventions are explicitly different; the JSON masks are not strings in vertex order.

## 12. What this adds, and what transports

The finite baseline expands possible initial/current pairs. This construction instead derives equations by induction over a succinct native circuit, derives sufficient records by elimination, and checks them by identities. Its graph specialization derives the physical record template from connectivity and paths. It supplies an explicit record of optimal size, not merely an existence claim for an ideal observer with full memory.

The properties identifying another subject in this class are precise: independent binary initial coordinates; publicly specified linear signal composition; uniformly available, non-mutating pre-release probes; an explicitly specified linear destructive readout; and a fixed linear task or a declared finite family of such tasks. A source with nonlinear gates, hidden-dependent action legality, uncontrolled measurement error, or undocumented access does not satisfy this contract merely because its picture looks like a circuit. Its native laws must first justify another theorem or the general finite model.

An invertible coordinate change x′=Px preserves the criterion when A′=AP⁻¹, B′=BP⁻¹ and T′=TP⁻¹. Kernel inclusions and the retention dimension are unchanged. That algebraic redescription preserves acquisition costs only if each primitive reading and its price are transported too. Replacing one native three-input XOR port with three separately charged sensors is not cost-neutral.

The algebra and the source-relative provenance transport to paper records, instrument displays, software views and other media implementing the same laws. What depends on the medium is how identities are recognized, how flashes are acquired, how marks persist and can be overwritten, how trustworthy copying is established, and how much acquisition, writing, layout and readback cost. The diagrams are an inspectable execution of the protocol; they do not confer access absent from those laws.

## 13. Relation to the supplied project references

The linked [selection-tracking workbench](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f969017/tools/engines/selection_tracking/README.md) specifies finite motion/observation inputs, belief-based scheduling, and separate bounded-register searches. The present finite baseline keeps that distinction between a possible source history and charged reader memory. The added structural result here derives an explicit parity record and its optimal size from a compositional source, then handles irreversible loss of access to the original values.

[Q161](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f969017/docs/research/open/Q161-request-01.md) asks for progressive readings of a fixed source; [Q156](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f969017/docs/research/open/Q156-request-01.md) asks what survives lawful redraws. Here source access can disappear, and the target remains a fact about the initial state. Those references identify adjacent requirements; no solution to them is assumed in any proof above.

## 14. Closure of the request

| Requested issue | Resolution |
|---|---|
| Native source, observations, records, knowledge and costs | Section 1, implemented circuit and graph contracts |
| Both small controls | Sections 2–3, independently solved finite games |
| Pairwise experiments versus one policy | Section 2 and the kernel/counterstrategy proofs |
| Derived design on a growing family | Sections 5–7: circuit compilation, row-space criterion, trees and path accumulators |
| Defeat every strategy in impossible cases | Section 5 kernel witness; Section 6 adaptive flip proof; Section 8 native disconnected example |
| Strongest remaining guarantee and attainable repair | Sections 5.4 and 8.3 |
| Retained versus erased original evidence | Sections 1 and 9 |
| Reader commitment and late questions | Sections 3 and 7 |
| Independent instances, changed task/law, harmless redescription | Section 8 and reproducible fixtures |
| Before/after diagrams and a fresh-reader trace | Section 8.1, SVG/HTML files and generated traces |
| Reproducible construction and checking, including failure | Section 11 and the complete executable bundle |
| Fixed-source trees, copies, snapshots, retain-everything and symbolic baselines | Section 10 |
| Existence versus cost optimum; medium dependence | Sections 5–7 and 10–12 |

Every item is resolved for the declared class and controls. The scope of each optimum and the historical-evidence assumption are explicit parts of the result.
