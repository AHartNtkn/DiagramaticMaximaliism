# Q88 · Vocabulary

The terms below refer to the finite declarations in this bundle. The exact field names and operation grammar appear in [SCHEMA.md](SCHEMA.md). Derivations and counterexamples appear in [PROOFS.md](PROOFS.md).

## Mathematical data and reading access

| Term | Exact meaning |
|---|---|
| Subject and state | A declaration specifies ordered finite integer domains, a constraint, and semantic expressions. A state $s$ is one legal assignment. Its integer index is its position in the filtered Cartesian-product enumeration. |
| Task $q$ and task map $T$ | A task ID names an expression $T_q$ evaluated at the unknown state. $T(s)$ is the tuple of answers in task declaration order. |
| Feasible layout family | The finite set of rendering and access declarations allowed in a comparison. In the Pareto calculation each declared layout contributes once, with its selected repair. |
| Semantic entity | A declared ID with a kind, label, value, and ordered list of incident entity IDs. For an edge the two incident IDs identify its endpoints. Two entities can have equal values or coordinates and retain different IDs. |
| Law and witness | A law ID names a Boolean expression asserted for every legal state. A witness ID identifies a record with a kind, label, Boolean activity flag, value, and ordered list of incident entity IDs. Witness activity is evaluated at the current state. |
| Scene $\Phi_\ell(s)$ | Per-entity visual attribute records for layout $\ell$ at state $s$. Each record supplies $x,y$, hue, integer-or-null number, and nonnegative integer shape code. |
| Raw and repaired | “Raw” uses the original shape expressions. “Repaired” uses the selected shape replacements. Either choice can be viewed under any projection. |
| Projection $\pi$ | A function on scene attributes applied before native queries. Full preserves all fields. Hue merges red and green, grid takes the floor of each coordinate divided by a fixed positive rational, and both applies the two changes together. |
| Grounded call | One catalogue entry with an operation type and fixed entity selectors. A reader may adaptively choose its next entry using earlier outputs. |
| Parallel geometric call | One unit-cost operation on all of its selected coordinates or hues, returning one declared result. For example, `same_y` compares every selected ordinate for equality. |
| Ordered accessibility tree | A finite state-independent rooted tree, with ordered children and an entity-to-site map. Every entity has one site. A site can be an unassigned landmark. |
| Sequential or formal tactile reader | A reader initializes its cursor at the root. It can navigate locally and read one named scalar field at the field's site. Numbers charged for moves and reads are specified operation costs. No physical tactile measurement enters the definition. |
| Effective signature $O$ | The ordered list of outputs of every permitted probe at the scene after projection. For sequential access, site reachability and repeatable reads permit acquisition of the whole list. |
| Belief $B$ | The nonempty subset of legal assignments still consistent with the transcript of a task reader. |
| Per-task optimal cost $d$ | Least worst-case sum of read and navigation charges over exact adaptive decision trees, with $+\infty$ if none exists. JSON `null` denotes infinite cost in cost fields. |
| Suite cost $C$ and cost vector | Sum of the per-task optima, with a fresh reader for each task. The three coordinates in order use full visual, full sequential, and jointly projected visual access. |
| Simultaneous optimum | A feasible layout in the intersection of the coordinate-wise minimizer sets. A strict inversion between two coordinates can make this intersection empty. |
| Pareto front | All feasible layouts for which no other feasible layout is weakly better in every coordinate and strictly better in at least one coordinate. |

## Warrant and redundant channels

| Term | Exact meaning |
|---|---|
| Kernel and fiber | $\ker f=\{(s,t):f(s)=f(t)\}$ is an equivalence relation. The fiber $f^{-1}(z)$ is the set of states sent to one specified value $z$. |
| Task warrant, or adequacy | $\ker O\subseteq\ker T$. Equivalently, each observed signature determines a unique answer tuple. A warranted task may still require multiple calls. |
| Task-separating collision | Two distinct assignments with equal effective signatures and unequal answers to at least one named task. |
| Cue implication | The statement “if the named probe returns true then the named task has the declared answer”. Its counterexample is a state satisfying the antecedent and falsifying the conclusion. |
| Channel-collapse deception | A previously sound cue implication has an explicit counterexample after projection. A collision proves ambiguity. The failed implication identifies the false inference. |
| Surviving redundant channel | A chosen extra readout $H$ accessible after projection. If all old reads are preserved, the augmented signature has kernel $\ker O\cap\ker H$. |
| Orthogonal to task-separating collisions | For each pair merged by the preserved reads with different answers, at least one redundant read distinguishes the pair. When this holds for all pairs of unequal states, the augmented signature determines the whole state. |
| Minimum repair | An adequate subset of declared shape candidates of least cardinality. Adequacy must hold for the full visual, full sequential, and joint-projected visual readers. The tie break uses the least tuple of candidate indices in declaration order. |
| Independent / collaborative warrant | Independent warrant requires each reader to determine its own requested answers. Collaborative warrant allows all readers on the same assignment to pool observations, intersecting their kernels. |

## Editing and synchronization

| Term | Exact meaning |
|---|---|
| Legal action ID | One guarded edit in a state. Its ID, source, simultaneously computed target, and ordered witness IDs distinguish it from any other edit even when endpoints agree. |
| Structured visual / linear editing view | Two encodings of one semantic assignment and its complete records. The visual encoding uses ordered lists and the linear encoding uses typed sections and keyed leaves. Both store the context and access tree. The available reader catalogue governs access to the projected viewport separately. |
| Bridge $\beta$ | A bijection of legal full views together with ID bijections preserving task answers, typed fields, ordered incidence, and all labelled legal transitions. |
| Edit commutation | Translating the result of an enabled visual edit equals executing its corresponding linear edit after translating the source view. |
| GetPut, PutGet, PutPut | In order, $p(v,g(v))=v$, $g(p(v,l))=l$, and $p(p(v,l_1),l_2)=p(v,l_2)$. Here $g$ is get and $p$ is put. These laws admit projections with retained complements. |
| Constant complement | A fixed set $K$ for which the source bijects to $Y\times K$, get returns the $Y$ entry, and put replaces the $Y$ entry while preserving the $K$ entry. |
| D2 input and action anchor | After quantization to integer SVG coordinates, choose an enabled action or no-op minimizing exact squared Euclidean distance to its anchor. A tie rejects and retains state. Accepted positions map to semantic choices via their selected IDs. |
| Cross-pane focus | A typed ID for an entity, witness, or enabled action. Setting it in either pane selects the same ID in the other. Traversal of the editing interface and charged movement of a task reader have separate rules. |
| Lossy summary | The declared tuple of summary expressions. A pair of assignments can yield the same tuple and differ in task answers, witnesses, entities, or legal actions. A witness-sensitive summary counterexample gives the exact pair and differing IDs. |
| Mathematical accessibility | The proved access, navigation, observation, and synchronization properties under the stipulated rules. Human reading performance and the behavior of particular assistive devices fall outside the theorem domains. |
