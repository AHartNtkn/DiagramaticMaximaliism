#import "theme.typ": *

// =========================================================================
// CHAPTER 8
// =========================================================================
= Interactive Editing, Repaint Locality, and Continuous Dragging

#opening-puzzle(title: "Opening Puzzle · One Bit Flipped, One Rod Straightened")[
  Two everyday interactions test the heart of an interactive math interface. First, a user edits *one* letter on the far left of a displayed word or tree: can we promise that nothing more than $R$ steps away will repaint, *and* that undoing any sequence of edits restores every hidden track without path-dependent drift? Second, a user drags the free handle of two hinged unit rods smoothly out to full extension $r = 2$ and pulls back: how many bits of memory are needed to remember which side the elbow bent toward---and why does dragging two unnamed points through a half-turn force *two* stateless modes?
]

== Compiling Discrete Rewrites into Continuous Local Motion

Suppose your domain specifies a discrete rewrite system (strings or port graphs) plus a finite list of contextual equations stating which parallel rewrite histories should count as the same proof or motion. Can we build a continuous geometric state space in which every elementary rewrite is a bounded-support local animation (dimension $<= 2$), disjoint rewrites slide past each other independently, and directed piecewise-linear (PL) homotopy classes of paths match the discrete history category *bijectively*?

- *Any supplied finite list of equations compiles faithfully (`Q12`):*
  - *Adjacent permutation swaps (round 01):* Monotone finite-PL paths avoiding triple coincidences realize *exact commutation classes* (crossing lists per token).
  - *Finite string-rewrite presentations (round 03):* Compiling each parallel-path equation into ordered 2D triangles plus a reversible local cap (without requiring cancellation!) realizes every presented history category bijectively on completed words, proved via barycentric threshold rounding.
  - *Branching rooted port graphs (round 04) & coarse unrooted port graphs (`Q12` extension):* Retaining finite proxies + attachment tables extends exact local PL realization to arbitrary rooted port-graph rewrites (with linear resting size), and shuffle triangulation + quotienting *after* triangulation extends it to unrooted port graphs modulo isomorphism (where e.g. two identical edits on opposite sides of a 4-cycle collapse their parameter square to the triangle $0 <= s <= t <= 1$).
- *Tracking a selected site through a rewrite (`examples.md`):* When a site is selected on a directed cycle, an explicit rotation carries the mark forward, deletion clears it, and splitting a 2-cycle into a 4-cycle leaves two symmetric descendants exchanged by a half-turn---so an invariant editor must select *both* descendants or clear the mark unless extra boundary orientation distinguishes one child.
- *Deciding whether a finite list of equations collapses ALL parallel histories (`Q14`):* What if you don't supply the path equations, and instead ask whether *some* finite list of concrete contextual equations forces every pair of parallel directed histories to become equal? Even when the rooted port-graph system is *guaranteed terminating and confluent with linear run-length bound $f + 3$*, #qid("Q14") proves this question is *undecidable*! (A Turing machine consuming 1 fuel vertex per step creates two parallel $(n+2)$-step histories from an $n$-fuel chain whose every proper contiguous subpath is unique, yielding finitely many exceptions iff the machine halts.)

== Repaint Sensitivity, Spatial Radius, and Coherent Undo

Now examine what happens when a user edits a single position of a synchronized display. Look carefully at @fig-repaint: *three* distinct interface costs are easily confused, and separating them explains every theorem in this section!

#guide-figure(
  "../figures/fig11_repaint_locality.svg",
  [Separating three distinct repaint guarantees (`Q16`, `Q26`, `Q27`). Top: *Prefix-XOR* forces a single edit on bit 1 to repaint the entire suffix (unbounded Hamming count *and* unbounded spatial radius). Bottom: *First-bit-to-last-site* changes only *1* cell anywhere (bounded Hamming sensitivity, `Q16`), yet at unbounded distance $n - 1$ from the edit (failing spatial locality, `streaming-and-locality.md` / `Q26`).],
  full: true,
  label-name: "fig-repaint",
)

=== 1. Read-only synchronized displays: sensitivity & spatial radius are DECIDABLE!

Given a total synchronous regular compatibility relation (saying which display words or tree annotations are valid for each input), we want a regular display selector with minimal visual disruption on single-site input edits:
- *Bounded Hamming sensitivity on words (`Q16`):* Asking whether a regular selector exists that changes at most $K$ output sites *anywhere* in the word (for some unprescribed finite $K$) is *completely decidable*, synthesizing both the regular selector and its exact worst-case sensitivity bound! (Subtlety: regularity matters---the relation fixing sorted binary words $0^* 1^*$ admits non-regular sorting with sensitivity 1, yet *every* regular selector for it has unbounded sensitivity!)
- *Bounded spatial repaint radius on words (`streaming-and-locality.md`):* Asking whether a regular selector exists that never changes any site at distance $> R$ from the edit (even allowing the selector to depend on word length and absolute position!) is *completely decidable* via ultimate periodicity of block-effect sets $C_j$, synthesizing $(F, R)$ without any pre-supplied bound on $R$ or state count.
- *Optimal spatial repaint radius on ordered branching trees (`Q26`):* For same-rank label substitutions on ordered trees (where the policy may inspect the entire tree shape at load time), *deciding whether a finite repaint radius exists AND synthesizing a regular policy attaining the exact minimum radius* are both *decidable*! (*Proof idea:* Partition trees into zones of height $<= 2 k$; a single tree automaton tracks parent-zone compatibility with child pivot sets, and level-by-level transition maps over a finite domain are ultimately periodic, giving an effective finite cutoff on $k$.)
- *Shape-changing tree edits (`reversible-edge-edits.md`):* Once edits can *rewrite tree shapes* via a finite library of linear local pattern replacements, deciding bounded repaint radius on surviving nodes immediately becomes *undecidable* (recursively inseparable via reversible 2-stack machines beside an arbitrarily long unary padding tail!).

=== 2. Editable partial views: the razor-sharp Path-Independence Wall

Now allow the user to *edit* a partial view directly while hidden data sits underneath, demanding exact undo! Here four results fit together like clockwork:

#guide-table(
  columns: (1.65fr, 1.0fr, 2.15fr),
  full: true,
  headers: ("Editable Partial-View Guarantee", "Status", "Exact Characterization & Boundary"),
  rows: (
    ([Finite display graph + hidden fibres: equivariant, reversible, *path-independent* updates #qid("Q13")], pill-yes(label: "Decidable (NP-c)"), [Exists iff each component's states partition into *admissible sections* invariant under the component stabilizer. NP-complete already with 3 hidden states per display (3-coloring reduction).]),
    ([Unbounded words: *single-edge* local undo with bounded repaint radius (`reversible-edge-edits.md`)], pill-yes(label: "Decidable + Min R"), [Exact rational linear algebra! Equal exterior-class fibre counts across $b arrow.r c$ stabilize in $<= |Q|$ subspace drops, computing the *exact minimum radius $R$* and a synchronous regular bidirectional policy.]),
    ([Unbounded words: exact undo + *path independence* + uniform finite repaint radius #qid("Q27")], pill-semi(label: "Undecidable"), [Undecidable even for a letter projection with equal-sized fibres at every length! Positive automaton enumeration still certifies feasible inputs. (48-state finite obstruction has a 9-cycle chart overlap forcing fractional weight $1/2$.)]),
    ([Multi-pane menu repaint tradeoffs (`reversible-edge-edits.md`)], pill-yes(label: "Exact Pareto"), [Automaton cycle/longest-path analysis computes the *entire* Pareto frontier of `(pane count, worst-case repainted cells, worst-case distance)` subject to joint separation!]),
  ),
)

#sidenote(title: "Why path independence hurts")[
  Compare rows 2 and 3! Every single edge of the 48-state obstruction in `Q27` admits a clean radius-0 inverse, yet the 24 radius-0 global charts overlap in a connected graph containing an *odd 9-cycle*---blocking any global integral partition!
]

== Continuous Dragging, Singularities, and Mode Budgets

Now move from discrete letters to *continuous mechanisms*: a space $E$ of internal realizations (assemblies) projecting via a continuous semialgebraic map $p: E arrow.r B$ onto visible draggable controls $B$. Look at the two canonical pictures in @fig-dragging.

#guide-figure(
  "../figures/fig12_dragging_singularities.svg",
  [Panel A: Two unit rods pinned at $(0, 0)$ with handle on $(r, 0)$, $1 <= r <= 2$ (`examples.md`, `dragging.md`). Both elbow branches $(r/2, plus.minus sqrt(1 - r^2/4))$ merge at full extension $r = 2$; a 2-sheet covering (1 saved sign bit) restores either assembly on reversal. Panel B: Rotating two unnamed points through $180 degree$ closes a loop in unordered space while swapping their handles (`Q23`), forbidding any single global naming rule yet solved cleanly by two open modes ($x_1 eq.not x_2$ and $y_1 eq.not y_2$).],
  full: true,
  label-name: "fig-dragging",
)

Five crisp theorems in `dragging.md` and #qid("Q23") classify every natural dragging guarantee:

1. *Offline prescribed drag tracking (`dragging.md`):* Given a semialgebraic mechanism $p: E arrow.r B$, initial assembly $q_0$, and prescribed continuous semialgebraic drag $gamma: [0, 1] arrow.r B$, deciding whether $gamma$ lifts continuously and constructing a semialgebraic lift are *completely decidable* (via Hardt triviality and real QE). Better still, for proper surjective $p$, *every* drag lifts from *every* initial assembly *if and only if $p$ is an open map* (decidable in FO over real algebraic numbers!). A concrete three-bar linkage pinned at $(0, plus.minus 3/4)$ with tip $P_x in [-1/10, 1/10]$ is proper and surjective yet blocks dragging right from $A = (-1, 0), P = (0, 0)$, catching non-openness cleanly.
2. *Finite covering branch memory through mergers (`dragging.md`):* Ask for a finite covering $pi: C arrow.r B$ decoding continuously onto $E$ (so each control point keeps finitely many continuation states).
   - On *compact triangulated surfaces with nonempty boundary* (for simplexwise-injective $p$), exact minimum sheet count is *computable* via cutting the surface to a disk and solving a finite integer linear program! (Two unit rods need 2 sheets; complex squaring $z mapsto z^2$ on the closed disk defeats *every* finite cover because boundary degree would satisfy $2 k = 1$, even though $z mapsto z^2$ is open so every single drag lifts!)
   - On *periodic controls (the 2-torus)*, feasibility at unbounded degree is *undecidable* (encoding periodic Wang tilings!).
3. *Continuous causal online lifting (`dragging.md`):* Ask for a single *causal* lifting rule $(e, gamma) mapsto tilde(gamma)$ continuous jointly in initial state and path.
   - *General compact semialgebraic maps:* *Undecidable*---already for *open* height maps $p: C Y arrow.r [0, 1]$ on closed cones $C Y$! Why? A continuous causal policy exists *if and only if* the fibre $Y$ is *contractible* (undecidable for finite simplicial complexes!). For $Y =$ interval, an explicit causal formula works; for $Y =$ circle, every individual drag lifts yet *no* continuous online policy exists.
   - *Finite fibres & finite graphs:* *Completely decidable and constructive!* A proper semialgebraic map with finite fibres admits a continuous causal online policy *if and only if* *$p$ is a covering map* (tested via openness + local injectivity in real QE, synthesizing a finite atlas of local inverse charts). For finite graph-to-graph maps, covering reduces to forbidding collapsed edges over nonisolated controls and verifying bijection of incident edge germs at every vertex!
4. *Alternating discrete panes & loop holonomy (`dragging.md`):* On finite update tables, checking inverse commands and declared commuting squares is decidable, and minimizing loop-holonomy "surprise" (maximum hidden states moved by any loop at a base display) is computable over fundamental cycles of a spanning tree. Remember from the 4-position star: putting two swaps in different panes does *not* make them commute if they share the center!
5. *Stateless continuous role-assignment mode budgets (`Q23`):* Suppose an editor sees $n$ distinct moving points in the plane without saving drag history, and must assign roles modulo an interchange subgroup $H <= S_n$ using $r$ open stateless modes (each continuously choosing an $H$-coset).
   - *Full naming ($H = \{1\}$):* Exact minimum mode count is
     $ r_"opt" (n, \{1\}) = n + 1 - min_(p " prime") s_p (n), $
     where $s_p (n)$ is the base-$p$ digit sum of $n$!
   - *Universal $+1$ constructive algorithm:* For *every* $n$ and *every* subgroup $H <= S_n$, a terminating algorithm constructs a working open cover using at most *$r_"opt" + 1$ modes* (searching for an $S_n$-equivariant map to the $r$-fold join of $S_n / H$ that becomes ordinarily nullhomotopic).
   - *Exact classifications:* 1 mode iff $H = S_n$; 2 modes iff $H = A_n$; the *4-mode budget is completely decided for every input*; exact optima are computed for every subgroup at $n <= 5$, $n = 10$, and $n = 14$! Look at the surprise at $n = 10$: selecting *1 distinguished point* costs *6 modes*, whereas selecting an *unordered pair* costs *9 modes*---the exact same cost as naming all 10 points! (The tiny remaining $\pm 1$ exact-optimum gap---e.g., 3 vs. 4 modes for transitive 6-point actions of $A_5, S_5$---is cleanly deferred since a working 4-mode cover already exists.)

#takeaway-box(title: "Honest Promises for Editable & Draggable Interfaces", ids: ("Q12", "Q13", "Q16", "Q23", "Q26", "Q27"))[
  Keep five promises strictly distinct in your design brief: (1) *read-only Hamming or spatial locality* (`Q16`, `Q26`, decidable), (2) *per-edge local undo* (`reversible-edge-edits`, decidable + optimal radius), (3) *global path-independent local undo* (`Q13` finite NP-c; `Q27` unbounded undecidable), (4) *offline drag lifting vs. continuous online causal lifting* (open maps vs. covering maps on finite fibres), and (5) *stateless open modes* (`Q23`, constructive within $+1$ mode for every symmetry group, plus separate handoff rules for live drags).
]
