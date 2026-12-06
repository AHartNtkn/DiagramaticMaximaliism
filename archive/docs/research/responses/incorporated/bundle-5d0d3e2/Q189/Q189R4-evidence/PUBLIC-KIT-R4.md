# Public authoring kit R4: named schedules and synchronized state panels

This kit is sufficient to author a new finite prerequisite exercise, export it, import another author's export, choose new prerequisite cards or renamed copies, and calculate exact results. No previous exercise, private construction record, answer table, or external mathematical reference is required. The complete implementations are `designer_engine.py` and `designer_panels.py`, using Python 3's standard library. `public-kit-r4.json` gives the machine-readable contract.

## 1. Native meaning and public identities

A job identifier is an ASCII string matching `[A-Za-z][A-Za-z0-9_]*`. Literal identifier equality is job identity. A declared job is performed exactly once. Distinct identifiers designate distinct jobs, even when their prerequisite patterns are isomorphic. Order identifiers by ASCII lexicographic order; compare sequences lexicographically.

A prerequisite arrow `u → v` means that `u` is performed before `v`. A legal order is a sequence listing every declared job exactly once and satisfying every arrow. A job's finishing rank is its 1-based sequence position. There is one unit-time worker and no idle time. The empty declared set has one legal order, `[]`. A directed cycle has no legal order.

Import takes the union of declared identifiers and prerequisite clauses. Equal identifiers on different imported panels designate one performed job. Clause repetition and import order have no effect. Printing the same panel twice does not make an independent copy.

A renaming is a total injective map on the imported panel's declared identifiers, applied before import. It creates a renamed value without modifying the earlier value. A renamed copy is independent of another panel when their declared identifier sets are disjoint. If a target identifier is already declared by another imported panel, native union identifies those jobs.

An authored case ID identifies an authoring record. It is not a job identifier and has no effect on mathematical equality. Two exercises are mathematically equal exactly when their declared identifier sets and sets of legal sequences are equal. There is no implicit renaming.

**Every declared identifier remains public under this kit's unrestricted contract.** A later author may mention any one in a new card, query its rank, or rename it. The phrase “declared by only one factor” in a join does not mean hidden from later authors.

## 2. Two actual drawable forms

### 2.1 Compact prerequisite panel

Write the complete declared roster at the top of a panel. Draw one labelled job mark per identifier and directed prerequisite arrows between marks. Isolated marks must remain declared. Crossings without a labelled job mark have no effect. Duplicate printed marks with the same identifier are aliases for one job, not additional jobs.

Import overlays panels by literal identifier: identify equal named marks and retain the union of arrows. Apply a renaming to every roster label and arrow endpoint before such an overlay. Arrows may be transitive shortcuts; they need not be cover relations.

A path of one or more arrows from `u` to `v` forces `u` before `v`. If a cycle appears, replace the arrow drawing by a cross `×` with the complete roster still written next to it. This is an inconsistent panel. Its future imports remain inconsistent, while their rosters are still unioned. A cross on an empty roster is illegal: native rules on no jobs cannot be inconsistent. For a nonempty roster, the cross has a native realization by adding `x → x` for any declared `x`.

Canonical compact export removes transitive shortcuts in an acyclic panel and writes the cross as `inconsistent: true`, with no arrows. Thus an export retains the named strict partial order or inconsistency and the complete roster; it need not retain the original clause list.

### 2.2 Expanded schedule-state panel

The second drawable form performs a different calculation. Write the declared roster `S` at the top. Draw a state vertex labelled by a finite set `I ⊆ S` of jobs already performed. Its label is an exact set, not a list in execution order. Mark `∅` as start and `S` as finish. Draw a directed arrow labelled `j` from `I` to `I ∪ {j}` precisely when `j ∉ I` and all prerequisites of `j` are members of `I`.

For an acyclic prerequisite panel, draw exactly the downward-closed subsets of its reachability relation: `I` is downward closed when `v ∈ I` and `u < v` imply `u ∈ I`. Draw all the eligible single-job arrows just specified. Each arrow increases the cardinality of the state label by one. Put states of cardinality `k` on row `k`; this makes the rank calculation visible.

An inconsistent panel is the cross with its roster and no productive states or arrows. An empty panel is one state `∅`, designated both start and finish, with no arrows.

**State identity does not identify path history.** Two distinct prefix sequences can reach the same performed-job set. They then have the same permissible future choices, so one state vertex suffices for future control. Their paths remain distinct and contribute separately to counts. Complete path labels, not state vertices, are native legal orders. A requested past-order witness is read from a path, never from its terminal set alone.

Within one panel, equal performed-job sets designate one state. Reprinting a state mark is an alias, and reprinting the same source/label/target arrow does not create another transition. The panel is a labelled directed relation, not a multigraph of independently counted parallel arrows. Canonical exports list each state and transition once.

Here is the primitive shape for two unconstrained declared jobs, using symbolic identifiers `u` and `v`:

```mermaid
flowchart TD
    e["∅ : prefix count 1"] -->|u| u["{u} : prefix count 1"]
    e -->|v| v["{v} : prefix count 1"]
    u -->|v| uv["{u,v} : prefix count 2"]
    v -->|u| uv
```

The two paths remain different sequences even though they finish at the same state. The extra prefix-count mark is computed by addition along incoming arrows; it is not an unexplained annotation.

## 3. Local composition of state panels

Let two panel rosters be `S` and `T`, with intersection `K = S ∩ T`. The following rule imports them without access to their construction histories.

1. Pair a left state `I` with a right state `J` only when `I ∩ K = J ∩ K`. The joined state is labelled `I ∪ J`. Its two restrictions recover the pair uniquely.
2. For a label `j ∈ K`, draw a joined `j` arrow exactly when both factors have a `j` arrow from the paired states. Perform those two arrows together, and write `j` once on the joined arrow.
3. For `j ∈ S \ T`, a left `j` arrow gives a joined arrow while the right state stays fixed. For `j ∈ T \ S`, apply the symmetric rule.
4. Keep the union roster, the paired start, and the paired finish. Delete states and arrows that lie on no start-to-finish path. If there is no such path, return the cross with the union roster.

The agreement test and the three arrow rules are local operations on the two drawings. The reachability trimming in step 4 is an explicit finite global graph calculation. It is charged, not treated as free geometry. No multiplication of separately summarized rank marginals is permitted.

For an inconsistent factor, import immediately returns the cross with the union roster. Renaming a state panel replaces identifiers in its roster, every state label, and every arrow label. A disjoint join gives ordinary interleavings. An overlapping join synchronizes matching names; it does not run a common name twice.

### Native construction from primitives

The empty panel, one-job declaration panels, and two-job prerequisite panels generate the whole native range by this join. A one-job panel has the single step `∅ --j--> {j}`. A prerequisite panel for distinct `u,v` is the chain `∅ --u--> {u} --v--> {u,v}`. A self-prerequisite is the cross on `{u}`. Import one declaration panel for each native job and one prerequisite panel for each native clause. This is a constructive recipe for every finite native input, including inconsistent inputs. Repeated declarations synchronize and do not duplicate execution.

## 4. Local reading arithmetic

For a consistent state panel, define `F(I)` as the number of start-to-`I` paths and `B(I)` as the number of `I`-to-finish paths. Write `F(∅)=1` and `B(S)=1`. Compute in increasing and decreasing row order:

\[
F(J)=\sum_{I\xrightarrow{j}J}F(I),\qquad
B(I)=\sum_{I\xrightarrow{j}J}B(J).
\]

The exact legal-order count is `F(S)=B(∅)`. For a job `j`, its histogram at position `k` is

\[
h_j(k)=\sum_{\substack{I\xrightarrow{j}J\\|I|=k-1}}F(I)B(J).
\]

Each product counts a prefix path, that specific step, and a suffix path. Their concatenation is a distinct complete sequence; every sequence with `j` at position `k` gives exactly one such decomposition. This supplies the required joint information instead of assuming independence.

The deadline count is `Σ h_j(k)` over `1 ≤ k ≤ min(d,|S|)`, or zero for `d ≤ 0`. Divide by the legal-order count and reduce by the greatest common divisor. With no legal order, every histogram entry and deadline count is zero, the fraction is `null`, and earliest/latest ranks are `null`. Otherwise earliest and latest are the smallest and largest positions with nonzero histogram entries.

For the first sequence, repeatedly choose the smallest outgoing job label whose target has positive `B`; for the last sequence choose the largest. This greedy rule is correct because sequence comparison is lexicographic and positive `B` means that a complete continuation exists. The empty panel returns `[]` for both. The cross returns `null` for both.

### Equality and first difference witnesses

Decode a consistent panel to its named forced relation: `u < v` exactly when no productive state has `v` as a member and `u` as a nonmember. Compare the declared rosters, inconsistency flags, and these relations. Two crosses are equal exactly when their rosters are equal. A cross and a consistent exercise are unequal.

For a lexicographically first left-only sequence, walk the left schedule graph with one extra Boolean indicating whether a prerequisite of the right exercise has already been violated. A step performing `j` violates the right exercise if a right predecessor of `j` has not yet been performed. Memoize whether a finish is reachable with that Boolean true, and greedily select the smallest arrow that can reach such a finish. If the rosters differ, any left sequence is automatically absent on the right, so use the left first sequence. If the right is inconsistent, use the left first sequence. If no left-only sequence exists, return `null`. Reverse left and right for the other witness. `designer_engine.py` implements this finite algorithm exactly.

## 5. Public export and commands

Two file formats are accepted. A compact drawing has fields `format`, `jobs`, `arrows`, and `inconsistent`, with format string `named-precedence-drawing-v1`. `jobs` is the roster; each arrow is `[u,v]`. In a canonical inconsistent export, arrows are empty. The Boolean cross still has the native realization stated above.

A schedule export has format `named-schedule-panel-v1` and fields `jobs`, `inconsistent`, `states`, and `steps`. Each entry of `states` is an array listing a performed-job set. A step is `[source_index, job_identifier, target_index]`; indices address the public `states` array. The roster and state members are written in ASCII order; states are sorted by cardinality and then lexicographically, and steps are sorted lexicographically. The start is the empty state and the finish is the full-roster state. Cross exports have empty `states` and `steps`.

These indices are public coordinates, not hidden native constants. Reordering an export's state array and updating step indices consistently preserves its meaning. The importer validates this meaning rather than inferring job identity from row numbers.

For a hand-authored schedule export, validation checks that steps add exactly one declared job, every state/step is on a complete path, and the whole panel equals the eligible-step graph of its decoded forced relation. This final equality test prevents an arbitrary selected subset of sequences from pretending to be a prerequisite exercise. A hand-authored compact drawing has no such extra restriction: every finite declared arrow relation is native input. Imported trusted generated panels may be validated once and then used through the local rules.

The following are complete command interfaces. Positional capitalized names denote the actual filenames supplied by the author; they are command arguments, not missing program implementations.

| Operation | Command |
|---|---|
| Canonical compact export | `python designer_engine.py compile DRAWING.json --out EXPORT.json` |
| Import compact drawings | `python designer_engine.py join LEFT.json RIGHT.json --out JOINED.json` |
| Empty compact panel | `python designer_engine.py join --out EMPTY.json` |
| Rename compact drawing | `python designer_engine.py rename DRAWING.json MAPPING.json --out RENAMED.json` |
| Expand to schedule states | `python designer_panels.py expand DRAWING.json --out PANEL.json` |
| Import schedule panels locally | `python designer_panels.py join LEFT-PANEL.json RIGHT-PANEL.json --out JOINED-PANEL.json` |
| Rename schedule panel | `python designer_panels.py rename PANEL.json MAPPING.json --out RENAMED-PANEL.json` |
| Recover compact native semantics | `python designer_panels.py decode PANEL.json --out DRAWING.json` |
| Count and observe compact input | `python designer_engine.py analyze DRAWING.json --observe JOB DEADLINE` |
| Count and observe schedule input | `python designer_panels.py analyze PANEL.json --observe JOB DEADLINE` |
| Native equality and both difference witnesses | `python designer_engine.py equal LEFT.json RIGHT.json` |

Repeat `--observe JOB DEADLINE` for additional requests. Omit it to obtain the job count, total, and first/last sequences. A renaming file is a JSON dictionary assigning every input identifier to a distinct valid identifier. Both programs print exact JSON by default and accept `--out` to write it. All integers use arbitrary precision. Invalid inputs produce a diagnostic and exit status 2. No third-party package or network connection is needed.

An author can use the Python functions `make`, `assemble`, `rename`, `export`, `Reader`, and `compare` from `designer_engine`; `expand`, `join`, `assemble`, `rename`, `decode`, `export`, and `analyze` from `designer_panels` supply the expanded operations. Export JSON, not an opaque in-memory class or a private source record.

## 6. Why this covers the unbounded native range

**Complete-path theorem.** Every start-to-finish path performs one previously unperformed job per arrow and finishes after performing the full roster. Eligibility enforces every prerequisite. Conversely every native legal sequence determines a unique sequence of performed-job sets and hence a unique path. These maps are inverse. The theorem includes the unique length-zero path for an empty roster. A cycle prevents a complete path, so inconsistency has zero count.

**Import theorem.** Restrict a joined legal sequence to each factor's roster. Its two prefix states always agree on the intersection; a common-name step advances both restrictions and a one-factor-name step advances only its own restriction. This constructs a path in the joined graph. Conversely a path obtained from the local join rules projects to legal complete factor paths and lists each union-roster identifier exactly once. It therefore satisfies the union of the native prerequisites. These constructions are inverse on complete labelled paths. Trimming removes only paths that could never contribute a complete order. This proves sound import, including unions that create cycles.

**Finite construction and soundness.** Every finite native card is constructed by the declaration and prerequisite primitives above. Induction over finite import and renaming expressions gives a panel for every native exercise. Conversely each admitted primitive has the stated native realization, and each admitted operation has just been proved sound. A validated directly authored schedule panel equals the expansion of its decoded native relation, so it too has a native realization. No non-native scheduling restriction is silently added.

**Canonical equality theorem.** In a finite acyclic relation, a directed path from `u` to `v` forces `u` before `v` in every legal order. If there is no such path, adjoining `v → u` cannot create a cycle, and the resulting finite acyclic graph has a legal order with `v` before `u`. Thus the common ordering of all legal sequences is exactly directed reachability. Equal native supports on the same roster therefore mean equal reachability, unless both supports are empty. All cyclic relations on the same roster have the same empty support. This proves the compact decoder and equality procedure.

**Substitution theorem.** Equal canonical compact data remain equal after any import and any valid common renaming, because taking transitive closure before union does not change the closure of the union; inconsistency remains absorbing. Induction proves equality after every finite permitted context. Equality is not merely agreement on a fixed set of deadlines.

## 7. What must survive future reuse, and what can be hidden

Unrestricted future reuse forces the full declared roster and every named reachability distinction of a consistent exercise. Suppose `u < v` holds in one exercise but not another with the same roster. The future card `v → u` makes the first inconsistent and leaves the second acyclic, giving zero versus a positive count. This context distinguishes the pair. Roster differences are already native equality differences. Even if only job counts were queried, equal-size distinct rosters can be distinguished by importing a declaration of a name present in one roster but absent in the other.

This does **not** force retention of duplicate clauses, original card boundaries, clause order, authored case IDs, transitive shortcut clauses, or construction history. All are absent from the canonical export. It also does not force retention of which particular cycle caused inconsistency: with the roster retained, every inconsistent exercise has the same future behavior under these operations.

The compact interface consequently retains all native mathematical structure up to the equality promised by the brief. A smaller unrestricted semantic quotient cannot work. The expanded state panel is a redundant but useful arrangement of that information: it exposes reusable future-control states, synchronized import, and local exact arithmetic. It is not claimed to be the unique possible drawing or the smallest encoding.

A genuinely narrower contract can hide more. If an exercise will never again be revised, joined, renamed, compared for native equality, or queried except for a fixed list of counts and histograms, that fixed result vector is sufficient. Under the different restricted contract of **only disjoint imports and total-count queries**, a pair `(number of jobs, legal-order count)` is sufficient, because importing `(n,a)` and `(m,b)` gives `(n+m, binomial(n+m,n)ab)`. This contract forbids every overlapping-name import and every named-rank, witness, or equality question. It is therefore explicitly weaker than the present authoring promise.

## 8. Costs, references, and independent transfer

With `n` jobs and `e` drawn prerequisite arrows, a compact panel uses `n` labels and `e` arrows plus its roster. Canonical closure/reduction is a finite global graph computation. The included closure implementation takes cubic time in `n` in a simple dense model; Python bit operations change constants and bit costs. The expanded panel has at most `2^n` states and `n·2^(n-1)` arrows. The number of sequences may be `n!`; the panel does not print them all. Local forward/backward counting takes one addition per arrow in each direction; histogram collection takes one multiplication per relevant arrow. Integer bit lengths and the cost of writing the identifiers/state sets are additional resources.

A direct local join initially examines pairs of factor states and the union roster, then performs graph reachability trimming. Validation of a hand-authored panel regenerates and compares its finite canonical expansion; this is explicit exponential work in the worst case. Neither the visible notation nor the finite implementation promises polynomial-time exact counting. There is no fixed job bound in the definitions or algorithms, although any actual execution is limited by available time and memory.

The mathematical claims above are justified by their proofs and the complete runnable programs; no external theorem citation is required to reconstruct them. Python 3 with its standard library is the only runtime reference. `public-kit-r4.json` records the formats and executable entry points, including validation commands.

For an independent transfer, the first author receives this kit, its JSON contract, and the two programs; chooses their own new native construction; draws or generates it; and exports a compact panel, an expanded panel, or both. The second author receives those public files and the export, chooses their own new finite continuation or rename, joins it, and computes the promised observations. The first author's original clause history is unnecessary. The kit does not choose either author's construction or continuation. Source-based auditing may occur afterward, independently of authoring and transfer.
