# Q118 · Linked views with explicit witness retention

## 1. Resolution and scope

This document gives a constructive solution to the request, with three separately stated results:

1. A finite relational-atlas construction derives source marks, target groupings, reading rules, edit ports, lift choices, and refusal certificates from the mathematical brief.
2. A uniform compiler handles every word length from a finite local seed. It constructs a quota decision diagram of complete compatible source executions, including first-disabled-step families, without tabulating all words.
3. A joint resource theorem proves a sharp retention/update requirement and two Pareto-optimal retention/read/update designs on an unbounded binary subfamily. Its quantifiers range over every design in an explicit binary-cell comparator.

The runnable package implements these constructions, supplies an independent checker, and generates interactive HTML and exact cell diagrams. The mathematical claims below are proved here. Executable claims are reproducible using the commands in §10.

The construction chooses a visual vocabulary. It does not infer a unique geometry, a preferred source in an ambiguous fibre, or a theorem about human preference. Those stronger statements fail for precise reasons proved below. This is the obtainable construction requested in the final sentence of the research endpoint, rather than an unproved stronger promise.

### 1.1 The formal input

A finite brief consists of:

- Nonempty finite named sets \(W,V\), and a total surjection \(p:W\to V\).
- A finite set \(E\) of command names, with partial functions \(e:W\rightharpoonup W\).
- Named finite-valued source readings \(r:W\to R_r\) and target readings \(s:V\to S_s\).
- Lists specifying source readings required in the source pane, source readings requested in the target pane, and named source distinctions \(d_1,\ldots,d_\ell\) whose preservation must be reported. Native target readings are available in the target pane.
- An exact-resumption flag for retaining the selected witness during a passive pane switch. A named distinction may itself be witness identity.
- Named authorized-lift relations \(L\subseteq W\times W\). A request specifies its relation name and requested target \(v'\).
- Optional explicit partial update policies. A policy is data supplied in the brief, not an ordering silently promoted into an update rule.
- Permitted relabellings of witness, target, command, reading, and reading-value names, preserving the supplied tables and task requirements. For automorphism certificates, the program validates supplied generators and computes their induced finite permutation group on witnesses, targets, and relation names; that action suffices to decide request-stabilizer fixed points.
The construction fixes the primitive vocabulary of §3.1 and the resource comparator of §7 explicitly. These are disclosed compiler choices, not configurable executable parameters.

Only finite mathematical data are supplied. In particular, the brief supplies no source diagram, target diagram, alignment, section of \(p\), or source chosen from each fibre.

The executable format uses JSON strings for state and command names. Reading values are JSON null, Boolean, integer, or string values. Any other finite value set can be given distinct string names. Floating-point observation values are deliberately outside this exact grammar. Arrays give serialization order; the compiler records its use of that order as a layout convention.

Two different uses of “retention” must remain distinct:

- **Passive resumption:** return to the same selected current witness after hiding a pane. This is a storage obligation.
- **Preservation under an edit:** the new witness has the same named reading value as the previous witness. This is a condition on an authorized successor.

Remembering an old value does not make that value true of the new witness. The output reports both stored selections and actual preservation. An application demanding an additional immutable pre-edit witness or an undo history must store and charge that information too. The resource theorem concerns exact resumption of the current selected source, not an unbounded undo log.

### 1.2 The uniform input

A seed consists of nonempty finite named sets \(A,B\), a surjection \(q:A\to B\), local readings, and partial local edits. For \(n\ge1\),

\[
W_n=A^{\{0,\ldots,n-1\}},\qquad
V_n=\{h\in\mathbb N^B:\textstyle\sum_bh_b=n\},
\]

\[
p_n(x)_b=\#\{i:q(x_i)=b\}.
\]

Command \((i,e)\) is defined exactly when \(e(x_i)\) is defined. Its result changes coordinate \(i\) to \(e(x_i)\) and leaves every other coordinate equal to its previous value. Thus positions are named; the target forgets both their projected-value arrangement and any local distinctions erased by \(q\).

The uniform API accepts the seed, word length, initial histogram, command sequence, optional requested trace, and optional selected word. It displays all supplied local readings and conservatively retains the entire selected word. This satisfies any requested subset of those readings and exact resumption; it does not minimize uniform memory for arbitrary task subsets or accept arbitrary uniform lift-policy tables. Count-only operation can omit a selected source, and the exact storage/read tradeoffs are implemented separately in §7. All family algorithms are generated from the seed and \(n\). The small-word enumerator is an independent reference oracle, not the uniform implementation.

## 2. Semantic contract and exact certificates

### 2.1 Selected source and target-only knowledge

A selected source starts from the singleton \(\{w\}\). Target-only knowledge starts from the entire fibre \(p^{-1}(v)\). These are different initial conditions even if a previously selected source has been retained off screen.

For a command sequence \(\sigma=e_1\cdots e_T\), define the execution from \(w_0\) recursively:

\[
w_j=e_j(w_{j-1})
\]

while the right side is defined. If the first undefined application is \(e_j(w_{j-1})\), the outcome is

\[
\operatorname{Fail}(j,e_j,w_{j-1};\,w_0,\ldots,w_{j-1}).
\]

Otherwise it is

\[
\operatorname{Done}(w_0,\ldots,w_T).
\]

Failure is a tagged alternative, not a target named “disabled.” The projected prefix is \(p(w_0),\ldots,p(w_t)\). It stops before the failing command.

The target-only result is the family of these complete outcomes indexed by their original sources. A reading over that family may return a set of possible values, a count of original sources giving each outcome, or a particular compatible execution explicitly marked as an example. None of those operations recovers a previously chosen source unless a retained record identifies it.

If two executions merge at a later witness, their current-state identities are equal but their original-source identities remain distinct. A set of current states suffices for some existential future questions; it does not by itself retain the requested provenance or source counts.

### 2.2 Requested projected traces

A requested trace has \(T+1\) targets \(v_0,\ldots,v_T\). It is compatible exactly when some original source completes the sequence and

\[
p(w_j)=v_j\quad(0\le j\le T).
\]

For each original source, the program records the complete actual execution until its first disabled command, and separately records the earliest projected mismatch, if any. A mismatch is not reported as a disabled command.

A finite incompatibility certificate gives one concrete rejection reason for every admissible original source:

- the first disabled step and its actual preceding witness; or
- a projected mismatch, with its step, requested target, and actual target.

The displayed reason is the earlier applicable one. Checking the start fibre, each preceding transition, and each listed reason proves that no original source realizes the requested trace. A compatible certificate is one complete source execution whose transitions and projections can all be checked directly.

### 2.3 What descends to the target

For any source reading \(r\), a target function \(\bar r:V\to R_r\) with \(r=\bar r p\) exists exactly when

\[
p(w)=p(z)\Longrightarrow r(w)=r(z).                 \tag{2.1}
\]

**Proof.** Necessity follows by applying \(\bar r\). Conversely, set \(\bar r(v)=r(w)\) for any \(w\in p^{-1}(v)\). Surjectivity provides \(w\); the displayed implication makes the result independent of that choice. \(\square\)

Failure at a particular \(v\) has a two-source certificate:

\[
p(w)=p(z)=v,\qquad r(w)\ne r(z).
\]

The target card displays both values and both sources. It then displays the exact set \(r(p^{-1}(v))\), rather than choosing one value.

For a partial edit \(e\), use the total tagged reading

\[
\widehat e(w)=
\begin{cases}
\operatorname{Target}(p(e(w)))&e(w)\text{ defined},\\
\operatorname{Disabled}&\text{otherwise}.
\end{cases}
\]

Equation (2.1), applied to \(\widehat e\), decides whether enabledness and the next target can be determined from the current target alone. Knowing only the next projected target does not identify a particular successor witness. A concrete target update is governed by the authorized-lift relation instead.

For sequence-level target inference, apply the same criterion to the tagged projected prefix together with its first-failure index. The complete concrete execution additionally records its original source and therefore cannot descend on a non-singleton fibre. One-step descent is not substituted for whole-sequence compatibility.

### 2.4 Authorized changes and preservation

For selected \(w\), relation \(L\), and requested \(v'\), define

\[
\Lambda_L(w,v')=\{z:(w,z)\in L,\ p(z)=v'\}.         \tag{2.2}
\]

The generator displays exactly this set. Its decision is:

| Eligible set | Output |
|---|---|
| Empty | Refuse the change, showing the missing authorized successor |
| Singleton | Identify the unique authorized successor |
| At least two elements | Display all lifts and ask for an explicit distinguishing choice |
| Explicit supplied policy defined on the request | Use its declared eligible successor and identify the policy |

No retention filter is silently added to (2.2).

For target-only knowledge \(v\), the result is the complete pair family

\[
\{(w,z):p(w)=v,\ (w,z)\in L,\ p(z)=v'\}.
\]

The generator and interface provide this preview explicitly. They retain each original-source/successor pair even when several sources admit the same successor, and show the eligible set and preservation results separately for every source in the initial fibre, including sources with no eligible lift. The preview neither consults nor changes a suspended selected source. To apply a concrete change, the learner explicitly adopts a source and then chooses an authorized lift; that adoption is not described as recovering an unknown earlier source.


For each eligible \(z\), the output gives

\[
K(z)=\{j:d_j(z)=d_j(w)\}.
\]

A particular distinction \(j\) is unavoidably lost when the eligible set is nonempty and \(j\notin K(z)\) for every eligible \(z\). Simultaneous preservation is possible exactly when some eligible \(z\) has \(K(z)=\{1,\ldots,\ell\}\).

These are different questions. For example, two eligible successors can have preservation vectors \((1,0)\) and \((0,1)\). Neither individual distinction is necessarily lost, but no successor preserves both. The package tests this case. For an empty eligible set the answer is “no authorized change,” not a vacuous assertion of inevitable loss.

A proposed unique successor that loses a required value is displayed with that loss before the interface applies a user-directed change. It is not described as a preserving round trip.

## 3. Constructing the visible operations

### 3.1 Chosen primitive vocabulary

The compiler chooses:

- fixed-address labelled cells;
- rows and columns;
- labelled groups;
- directed links between named ports;
- a distinct disabled-port symbol;
- selection marks;
- finite family branches and layered quota graphs;
- tables of checkable refusal evidence.

Every finite symbol can be compiled to a fixed binary code with a visible legend. Fixed addresses and symbol codes are conventions selected by the compiler. They are not claimed to follow uniquely from the subject.

The learner can inspect displayed cells, read their labels and values, follow a displayed link, select a displayed source, and choose an explicitly listed lift. A reader is not allowed an oracle that takes an opaque state identifier and consults an invisible unrestricted transition table.

### 3.2 The finite atlas

For every \(w\in W\), derive a source row containing:

1. the supplied witness name, used for concrete identity;
2. the values of the declared source readings;
3. its target \(p(w)\);
4. one port for every named edit: a link to the actual successor row or a disabled mark.

For every \(v\in V\), derive a target card containing:

1. its native target readings;
2. the group of precisely those source rows with \(p(w)=v\);
3. each requested source reading's exact value or possible-value set;
4. a counterexample pair whenever an exact source-reading inference is refused;
5. one-step projected outcomes with disabled alternatives retained.

Each authorized-lift relation is also displayed as a table of source/successor pairs. Request-specific lift cards are derived by restricting that visible relation to the selected source and requested target.

A source name is not the sole semantic mark. Readings, projection incidence, enabledness, and successors are visibly encoded. The interpreter reads these generated rows and ports; the browser interaction model does not consult a second hidden copy of the original transition brief.

The reference atlas exposes all supplied readings, even if the task requires only a subset. This is disclosed extra static information. It does not identify the current selected witness until a selection mark is present. A task-specific smaller design can omit unused columns after the sufficiency check below.

### 3.3 Source selection, suspension, preview, and resumption

The interface distinguishes these roles:

- the current explicit selection;
- a retained selection suspended during a pane switch;
- an example selected from a possible-outcome certificate.

The implementation has an active-selection record and a suspended-selection record. Selecting an example makes it the active selection; its separately labelled certificate records its provenance. A target-only preview does not modify either selected record. Choosing an example is an explicit operation and is labelled accordingly. If an earlier selection remains suspended, resumption restores that record, not the example. When both are retained, both storage channels are disclosed and charged.

A passive switch may omit the retained source entirely only when the task permits its loss. For the count-only control there are no source readings, position-sensitive commands, or exact-resumption requirement, so no source-dependent record is needed. With exact resumption, a source record is retained.

An actual source edit follows the selected row's displayed port. A disabled port has an unavailable control and leaves the selected source unchanged; a sequence preview records its first-disabled-step failure explicitly. A successful edit updates the selected source and its projected target. Repeating these rules gives actual outcomes for any finite interaction history.

### 3.4 Task-stable refinement

For deterministic source edits, initialize a partition by the tuple

\[
\bigl(p(w),\ (r(w))_{r\text{ required}},\
w\text{ if exact identity is required}\bigr).
\]

Refine each block by edit enabledness and successor blocks until no split remains. Each strict refinement increases the number of blocks, so at most \(|W|-1\) strict refinements occur.

**Proposition 3.1.** The resulting equivalence \(\equiv\) is the largest equivalence preserving those initial labels and every deterministic edit, including undefinedness. Equivalent sources have the same required observations and projected outcomes after every finite command sequence.

**Proof.** At termination each command is simultaneously disabled on equivalent sources or sends them to equivalent successors. Induction on sequence length proves the observation claim. Any equivalence satisfying the stated properties refines the initial partition. If it refines one refinement stage, its equivalent sources have equal enabledness and equivalent successor-stage labels, so it refines the next. Induction through termination proves maximality. \(\square\)

This quotient is an optional simplification and a sufficiency certificate. The executable authorized-lift decisions still use concrete witness identities. Its reported minimum task-memory number is explicitly scoped to the declared readings and deterministic edits. A quotient supporting additional nondeterministic relations would also have to preserve their successor-class sets; reconstructing particular chosen identities can require finer distinctions still.

### 3.5 Finite construction theorem

**Theorem 3.2.** Every valid finite brief has a terminating construction in the primitive vocabulary above such that:

1. selected-source readings have their actual specified values;
2. target-only readings are exact precisely when they descend, and otherwise are displayed as the exact possible-value family;
3. actual and possible executions, including first-disabled-step outcomes, have exactly the semantics in §2 for every finite sequence length;
4. every accepted projected trace has a compatible concrete source execution;
5. every refused exact reading or incompatible trace has a checkable visible certificate;
6. authorized changes have exactly the eligible set (2.2), expose individual and joint preservation failures, and never implicitly select among ambiguous lifts;
7. passive resumption preserves every specified retained distinction, including identity when requested.

The semantic families and certificate validity are invariant under consistent renaming. Transporting input enumeration transports the exhibited certificates; changing enumeration may produce a different valid example or counterexample. Pixel arrays and representative choices are not claimed to be canonical.

**Proof.** Construct the rows, ports, cards, and relations by the finite loops in §§3.1–3.2. All source-reading cells and ports are computed directly from their declared tables. Equation (2.1) proves the target-reading classification and its counterexample certificates.

For traces, at time zero place one execution record at each permitted original source. Suppose every live record at time \(t\) is the actual length-\(t\) prefix from its recorded original source. For command \(e_{t+1}\), inspect that record's current row. A disabled port yields the first failure because the record's prefix was live. An enabled port yields exactly its specified successor. No new original source is inserted. Every actual prefix is extended or failed in this way, so induction proves both soundness and completeness at every finite \(T\). Filtering these complete executions by the requested target sequence proves both kinds of trace certificate.

Equation (2.2) proves lift eligibility; evaluating the declared distinctions on each eligible successor proves all preservation statements. Retaining the specified source record proves passive resumption. Finally, consistent renaming transports every equality, table lookup, relation membership, and execution step. It therefore transports every semantic record and certificate. Input-list order affects only serialization, links' locations, and the disclosed example-exhibition convention. \(\square\)

This theorem does not depend on a test horizon. The induction covers arbitrary finite sequences, including ones whose length exceeds the number of states and ones with loops.

### 3.6 Cost of the finite reference construction

Put \(N=|W|\), \(M=|V|\), \(a=|E|\), \(r=\#\) source readings, and \(s=\#\) target readings. In units of bounded-alphabet symbols, the explicit static atlas uses

\[
O\bigl(N(1+r+a)+M(1+s)+\textstyle\sum_L|L|\bigr)
\]

records, plus the widths needed to encode supplied names and values. Source and target addresses need \(\lceil\log_2N\rceil\) and \(\lceil\log_2M\rceil\) bits when encoded, rather than treated as unit-cost unbounded symbols.

A target-only length-\(T\) preview can use at most \(N\) original-source rows and \(O(NT)\) recorded state names, or retain original/current pairs and reconstruct prefixes on demand. Expanded displayed histories cost their full output size. A selected witness can be retained by a global witness index using \(\lceil\log_2N\rceil\) bits, or by the sharper fibre code in §5.

These are atlas and trace bounds. Enumerating the induced relabelling group additionally stores \(O(|G|(N+M+\#\text{lift names}))\) permutation entries, and a displayed stabilizer certificate costs its corresponding output size. Finite group closure terminates but has no small-group-size guarantee. This finite reference construction is not a claim of optimal drawing size or constant reading cost. It is a constructive, visible semantic baseline on which the uniform and resource constructions improve.

## 4. The false-composition control

Use the exact five-state input from the request. The generated source ports are:

| Source | Target | \(e\) port | \(f\) port before repair |
|---|---|---|---|
| \(a_0\) | \(A\) | \(b_0\) | Disabled |
| \(a_1\) | \(A\) | Disabled | Disabled |
| \(b_0\) | \(B\) | Disabled | Disabled |
| \(b_1\) | \(B\) | Disabled | \(c\) |
| \(c\) | \(C\) | Disabled | Disabled |

From target \(A\), command \(e\) has a possible target-\(B\) outcome. From target \(B\), command \(f\) has a possible target-\(C\) outcome. However, the complete preview of \(e;f\) from \(A\) is:

| Original source | Actual prefix | First failure |
|---|---|---|
| \(a_0\) | \(a_0\xrightarrow e b_0\) | Step 2: \(f\) disabled at \(b_0\) |
| \(a_1\) | \(a_1\) | Step 1: \(e\) disabled at \(a_1\) |

These two rows certify incompatibility with \(A,B,C\). The \(b_1\) row is never inserted after the first step.

Adding \(f(b_0)=c\) changes one visible port. The first preview row then becomes the complete source execution

\[
a_0\xrightarrow e b_0\xrightarrow f c,
\]

whose projections are \(A,B,C\). The \(a_1\) row still fails at step 1. The repaired view therefore shows one compatible original source and one disabled original source.

The generated HTML displays the port difference, both complete preview tables, and the refusal or compatible certificate. Its selected-source control also demonstrates that a learner who selected \(a_1\) is not silently reassigned to \(a_0\).

## 5. Exact retention and what task changes do

Let \(D:W\to Z\) be the tuple of concrete distinctions to be recovered after a passive switch. At fixed target \(v\), suppose the complete retained state beyond \(v\) is a fixed-width binary string of length \(b_v\). Every witness-dependent channel counts toward that string, whether visible or hidden.

**Theorem 5.1.** Exact recovery of \(D(w)\) requires and admits

\[
b_v\ge
\left\lceil\log_2\left|D\bigl(p^{-1}(v)\bigr)\right|\right\rceil.       \tag{5.1}
\]

A single fixed width across targets is the maximum of these numbers.

**Proof.** Two sources with the same target but different required \(D\)-values cannot produce the same retained string: their decoder would have to return two different values. Thus at least the displayed number of strings is needed. Conversely, order the distinct \(D\)-values in each fibre, retain their binary index, and decode using the known target. The order is an explicit coding convention. \(\square\)

For exact witness resumption, \(D\) is identity. For binary words of count \(k\), (5.1) is

\[
b_{n,k}\ge\left\lceil\log_2\binom nk\right\rceil.
\]

For a general seed, write \(m_b=|q^{-1}(b)|\). The fibre size is

\[
|p_n^{-1}(h)|=
\frac{n!}{\prod_{b\in B}h_b!}\prod_{b\in B}m_b^{h_b}.             \tag{5.2}
\]

To prove (5.2), first choose which named positions have each projected label, giving the multinomial factor. Independently choose one of the \(m_b\) local states at each position of label \(b\), giving the product factor.

A rank code attains (5.1), but does not by that fact support cheap named-position readings or edits. Section 7 supplies the joint result.

If the only task is the count, and the brief supplies no position-sensitive readings, position-sensitive edits, or original-source resumption requirement, \(D\) is constant on each fibre. Zero additional bits suffice. The compiler's count-only control consequently has one task class per target. Changing the brief to request actual position bits or exact resumption splits the count-\(1\) fibre, and the generated source readings and retained data change accordingly.

For a binary source \(x\), a request to increase count \(k\) to \(k+1\) under the single-bit-flip relation has exactly

\[
\{x^{i\leftarrow1}:x_i=0\}
\]

as its eligible successors. The source pane can highlight those named zero positions. When several successors are eligible, the count supplies no preferred position among them. The \(n=2,x=00\) control exposes both \(01\) and \(10\); from \(01\) the request to reach count \(2\) has the unique lift \(11\).

## 6. Uniform compilation by local histories and quotas

This section gives the uniform algorithm, its complete-execution proof, and explicit resource bounds.

### 6.1 Local histories keep initial-state identity

Let the prescribed commands be \((i_t,e_t)\), \(1\le t\le T\). For every position \(i\) and every initial local state \(a\in A\), simulate the subsequence of commands addressed to \(i\).

The result records:

- the same initial state \(a\) throughout;
- the local state after every successful command addressed to \(i\);
- the first global step number at which a command at \(i\) would be undefined.

Untouched positions have the length-zero history with state \(a\).

For an unconditioned successful preview, let \(C_i\subseteq A\) be precisely the initial local states for which all commands addressed to \(i\) are defined. A global source completes the sequence exactly when its initial coordinate \(x_i\) belongs to \(C_i\) at every position.

If a target trace \(h^0,\ldots,h^T\) is requested, first require \(h^0=h\), the supplied initial histogram. At step \(t\), a candidate initial state for position \(i_t\) survives only if the corresponding local transition is defined and

\[
h^t-h^{t-1}
=
\mathbf e_{q(a_{\mathrm{after}})}
-\mathbf e_{q(a_{\mathrm{before}})}.                    \tag{6.1}
\]

Here \(\mathbf e_b\) is the unit histogram vector at label \(b\). Both local states in (6.1) come from that candidate's same initial local state and prior local edits.

If \(h^0\ne h\), the success family is empty. A zero projected delta is permitted when the edit changes the local witness without changing its projected label. An arbitrary delta that is not generated by an allowed local transition eliminates every candidate at the edited position.

This delta test works because exactly one named coordinate is edited at each step. It would not justify an independent-per-time choice of local states.

### 6.2 The quota decision diagram

Local constraints alone do not enforce the initial histogram. Construct a layered directed acyclic graph:

- Layer \(j\) means that initial states have been chosen for positions \(0,\ldots,j-1\).
- A node is a cumulative histogram \(c\) satisfying \(0\le c_b\le h_b\) and \(\sum_bc_b=j\).
- The root is \((0,0)\).
- For every \(a\in C_j\), place an edge labelled with the named choice \((j,a)\):
  \[
  (j,c)\longrightarrow(j+1,c+\mathbf e_{q(a)})
  \]
  when the new counts do not exceed \(h\).
- The accepting node is \((n,h)\).

Different initial states with the same projection give distinct labelled edges even if the endpoints coincide. Those edge labels preserve the local witness distinction erased by \(q\).

The prefix count recurrence is

\[
F_0(0)=1,\qquad F_0(c)=0\ (c\ne0),
\]

\[
F_{j+1}(d)
=
\sum_{\substack{a\in C_j\\d-\mathbf e_{q(a)}\ge0}}
F_j\bigl(d-\mathbf e_{q(a)}\bigr),
\quad d\le h.                                           \tag{6.2}
\]

The exact number of compatible original words is \(F_n(h)\). If it is positive, predecessor choices recover an accepting path and thus one original word. Replaying its local edits returns a single complete compatible source trace.

A displayed partial path is not itself a certificate of a compatible word. Only paths ending at the accepting quota are admitted. The HTML labels this rule and shows allowed local choices, quota nodes, edge choices, and prefix counts. The graph may retain dead partial branches for auditability; they are not presented as successful executions.

### 6.3 First-disabled-step families

Computing only \(C_i\) for the complete sequence would discard the requested failure information.

For every step \(t\), construct a separate family. At all positions require that the local commands at global steps \(<t\) are defined. At position \(i_t\), additionally require that the command at step \(t\) is undefined. Apply the same quota construction to these candidate sets.

Every accepted word in this family has first failure exactly \(t\). Conversely, every initial word with first failure \(t\) belongs to the family. These families are disjoint.

Without a requested target trace,

\[
|p_n^{-1}(h)|
=
\#\text{successful original words}
+\sum_{t=1}^T\#\text{original words first failing at }t.   \tag{6.3}
\]

With a requested trace, the first-failure families retain their unconditional meaning. The success family is additionally filtered by (6.1). The output separately reports the number of fully defined words rejected by the requested projections. A failure sample can consequently also show a prior projection mismatch; its failure-class membership is determined by its actual first disabled step.

This convention exposes both semantic questions without conflating an incompatible request with a disabled command.

### 6.4 Uniform representation theorem

**Theorem 6.1.** For every finite seed, every \(n\ge1\), every initial histogram, and every finite sequence of named-position partial edits, the construction above represents exactly all successful and first-failing original-source executions. With a prescribed target trace, its success-family accepting paths are in bijection with the compatible original words. It returns a complete compatible source execution exactly when one exists.

**Proof.** Fix an original word \(x\). Because edits at different positions do not change one another's local state, induction over global command steps proves that the actual state at position \(i\) is the simulated local state obtained from its original \(x_i\). This remains true when the same position is edited repeatedly. It proves the local definedness characterization and the first-failure characterization.

A complete labelled quota path chooses exactly one initial \(a_i\) at every named position. Its final quota is \(h\) exactly when the word \((a_0,\ldots,a_{n-1})\) has initial histogram \(h\). This correspondence is injective because path labels give every coordinate, and surjective because every candidate word determines those labels and cumulative quotas.

For a prescribed trace, suppose an accepting path exists. The initial histograms agree. At each step its selected local candidate satisfies (6.1), so induction on \(t\) proves that the actual histogram after step \(t\) is \(h^t\). All these steps are defined. Conversely, a compatible actual execution has each local candidate in \(C_i\), because its actual histogram increments satisfy (6.1), and its original word supplies an accepting quota path.

The count recurrence counts these labelled paths, including multiplicities from different local states with equal \(q\)-value. The first-failure families are exhaustive and disjoint by the unique first undefined step. The selected-source execution is the same recursion with the supplied word fixed, not with a quota-exhibited word substituted. \(\square\)

This proves arbitrarily long finite sequences uniformly in \(n\). Tests on small \(n\) are corroborating controls, not the argument for the theorem.

### 6.5 Negative certificates without word enumeration

For an incompatible uniform trace, output:

1. each local initial-state candidate and its simulated edit history;
2. any initial-histogram mismatch, or the displayed local-history data identifying a rejected candidate's first violated definedness or delta condition;
3. the surviving sets \(C_i\);
4. all reachable quota layers with their exact counts;
5. \(F_n(h)=0\).

The executable supplies the histories, supplied trace, allowed sets, and layers; a rejected candidate's failed condition is obtained directly by replaying its displayed local history against that trace. The independent checker does this rather than trusting a textual verdict.

To verify the certificate, reconstruct each candidate set from local simulation and (6.1), then verify the root and every instance of recurrence (6.2). A zero accepting count proves incompatibility. It is not merely evidence that a search failed to find a word.

When each \(C_i\) is nonempty but their required initial labels violate the global histogram, the certificate fails only at the quota layer. This distinguishes local feasibility from joint feasibility. For example, use the partial local guard \(g(0)=0\), undefined at \(1\). With two binary positions, initial histogram \((1,1)\), commands \((0,g);(1,g)\), and prescribed constant trace \((1,1),(1,1),(1,1)\), both local candidate sets equal \(\{0\}\), but no word satisfies the initial quota.

### 6.6 Derived visible marks for the family

From the seed, derive a visible local legend giving every local state's \(q\)-value, observation values, and all edit ports. For every \(n\), replicate its local cells at the named position addresses. No table of all \(A^n\) words is constructed.

The source pane displays:

- one addressed position tile per coordinate;
- its actual local observation marks when a source is selected;
- the actual local edit port at that coordinate;
- a labelled projection link to the lane for its projected value.

The target pane displays one lane per \(b\in B\), an exact count, and fixed-address tally marks if that chosen display variant is enabled. In target-only mode it displays candidate local states as possibilities, coupled by the quota graph. Marginal possible choices at different positions are never asserted to be freely composable.

A selected-position edit changes its local tile and the affected target counts. A target-only prescribed preview uses the quota family. “Select this example” explicitly adopts an exhibited source; it does not recover a previously suspended selection. The saved exact selection remains separately identifiable.

### 6.7 Uniform resource bounds

Put \(m=|A|\), \(r=|B|\), \(a=\#\) local commands, \(o=\#\) local readings, and

\[
H(h)=\prod_{b\in B}(h_b+1).
\]

The local legend has \(O(m(1+a+o))\) symbol records. Named positions and graph quotas use integers with \(O(\log(n+1))\) bits; local names and reading values use their supplied finite code widths.

For an obtainable coded-cell design, storing one local-state code per position uses at most

\[
n\lceil\log_2m\rceil
\]

bits, before any redundant visible reading caches. This is a source-store construction, not the storage size of the JSON/HTML reference interface. That interface also materializes selected source data in its position records, sample traces, active/suspended selections and rendered marks; every such persistent copy must be charged if that interface is used as a storage comparator. A position query reads at most \(\lceil\log_2m\rceil\) source-dependent bits and applies the static, visible finite legend. This bound counts source-dependent probes; a tariff that also charges consulting public legend cells must add those inspections. A local edit changes at most that many local-code bits. A binary target histogram occupies \(r\lceil\log_2(n+1)\rceil\) bits; changing two count fields changes at most \(2\lceil\log_2(n+1)\rceil\) target bits. If observation badges are cached at every position, add the sum of their code widths at every position and charge their changed bits too.

Local-history simulation uses \(O((n+T)m)\) local-state records and \(O(Tm+Tr)\) elementary work for transition and delta checks, apart from copying/displaying output.

One quota-family computation takes \(O(nmH(h))\) additions of nonnegative integers and \(O(nH(h))\) stored count/predecessor records if all certificate layers are retained. Counts are at most \(m^n\), hence have \(O(n\log(m+1))\) bits. A bit-operation bound follows by multiplying the arithmetic-operation bound by this count width, and charging quota-coordinate arithmetic separately.

Constructing the success family, every first-failure family, and the unconditional-defined count takes

\[
O\bigl((T+2)nmH(h)+(n+T)m+Tr\bigr)
\]

count-arithmetic operations, plus the size of the explicitly emitted source traces. Quota tuple copying and hashing add \(O((T+2)nmH(h)r)\) coordinate operations. Sorted layer output adds at most \(O((T+2)nH(h)\log(H(h)+1))\) tuple comparisons, each inspecting at most \(r\) coordinates. Displaying one sampled execution uses \(O(n(T+1))\) local-state symbols and \(O(r(T+1))\) histogram integers. Across the success and failure samples, \(O((n+r)(T+1)^2)\) records is a safe bound; this output is not treated as free.

The complete returned certificate stores \(O((T+2)nH(h))\) quota/count records, \(O((T+2)nm+(n+T)m)\) candidate/local-history records, and the emitted traces. Each quota/count record uses \(O(r\log(n+1)+n\log(m+1))\) bits, with adequate space for local-state/predecessor references. History records additionally carry global step numbers of width \(O(\log(T+1))\). The preceding count-bit estimate applies to quota additions; factorial, binomial, ranking, and other optional arithmetic must also pay for their own operations and intermediate bit lengths.

For a fixed seed, \(r\) is constant and \(H(h)\le(n+1)^r\), so the construction is polynomial in \(n\) and \(T\), with the stated integer-bit and output costs. When the seed itself varies, the dependence on \(r\) is explicit; no uniform polynomial claim in arbitrary \(r\) is made.

The quota data depend on the target, seed, and preview request, not on an undisclosed selected source. They are auxiliary workspace and certificate output. Any sample explicitly adopted as an actual selection becomes witness-dependent state and is charged accordingly.

### 6.8 General fibre ranking

Equation (5.2) gives a table-free rank/unrank algorithm for the chosen input order on \(A\). At a position, test possible local states in that order. After tentatively using \(a\), decrement the remaining count for \(q(a)\). Equation (5.2), applied to the remaining histogram, counts all suffixes of that branch. Ranking sums the sizes of earlier branches; unranking selects the unique branch interval containing the rank.

The branch intervals are disjoint, adjacent, and exhaust all valid completions. Induction on remaining positions proves ranking and unranking are inverse bijections. The package implements them for every seed, in addition to the specialized binary routines.

This is an information-optimal complement with a disclosed coding order. It is not asserted to be a fast observation method. The following theorem resolves that separate cost issue.



## 7. Joint retention, reading, and edit cost

This section is self-contained. Its lower bounds are proved below; the executable
checks in `resources.py` supplement those proofs rather than replace them.

### Comparator and workload

Take the seed `A=B={0,1}`, with identity projection, the local observation
`bit(a)=a`, and partial edits `up(0)=1` and `down(1)=0`. For every `n`, the full
source set is `{0,1}^n`, and the target is its histogram, equivalently its number
of ones. Positions have the public names `0,...,n-1`.

For the lower bound, restrict requests to the following workload of that full
system:

- Sources are `z=0^n` and `e_i`, where `(e_i)_j=1` exactly when `i=j`.
- At `z`, request `up` at any named position `i`; its successor is `e_i`.
- At `e_i`, request `down` at `i`; its successor is `z`.
- Request the actual bit at any named position, and require exact resumption of
  the selected source after either pane is hidden.

This is a restriction of requests, not an assertion that these sources are
closed under every local command of the full binary system. Other targets and
requests may use larger storage. A full-system design subject to the following
budgets on this workload is subject to every bound below.

The comparator is explicit:

1. The current target `k∈{0,1}` is a separate, inspectable binary cell. Static
   data, including `n`, named positions, the seed, the chosen algorithms, and
   fixed labels and geometry, do not depend on the selected source.
2. All other persistent source- or history-dependent state occupies a fixed
   addressable bank of at most `b` binary cells. Pad unused cells with zero.
   This includes visible marks, off-screen retention, selected-position
   pointers, caches, mode flags, coordinates, arrangements, and address maps
   whenever they convey additional source information. A source-dependent
   layout is therefore additional encoded state, not a free channel. On the
   restricted workload no source-dependent state may remain in an uncounted
   larger store. Target-only constants outside the bank are harmless.
3. The decoder must determine the exact current source from `k` and these
   cells. A source may admit several cell strings, depending on history. All
   those strings count against the same `2^b` possibilities. Algorithms may be
   adaptive. No canonical or history-free encoding is assumed for lower bounds.
4. A reading obtains source-dependent information only by inspecting binary
   cells. Let `t` be its worst-case number of inspected cells for one named-bit
   query, over all legal histories, positions, and current sources in the
   workload. Public input `i` and `k` are supplied. Computation on already read
   bits is unrestricted; it is not an additional way of inspecting memory.
5. Let `u` be the worst-case number of auxiliary cells whose values an allowed
   insertion or deletion changes. Counting write events instead would only
   increase this cost and preserves the lower bound. The target bit changes
   once on every successful workload edit, so total edit change cost is
   `U=u+1`. Edit-internal reads and arithmetic time are not the resource `t`.
6. Temporary arithmetic state is discarded at the end of an operation. A
   retained query result, a cached decoded word, or extra display produced by a
   mode switch is counted if it persists. A switch may hide the bank without
   erasing it; it may not create an uncharged expanded copy for subsequent
   one-probe readings. The theorem concerns this observation model, not human
   reading preference or native browser heap allocation.

Thus `b` is the maximal fixed-width auxiliary budget on the restricted workload,
not the minimum information content of one particular bit string. A drawing of
`n` source-dependent binary position cells uses `n` such cells even though the
promise of exactly one `1` reduces the number of allowed cell strings.

The current target is already known when interpreting the auxiliary state. In
particular, the same auxiliary string may encode `z` at target `0` and one
singleton at target `1`. This is allowed and is useful for the sharp bound.

### Theorem 7.1: a sharp update bound for every design

Write

\[
H(b,u)=\sum_{j=0}^{\min(b,u)}\binom bj.
\]

**For every comparator design implementing the workload**, exact resumption and
worst-case auxiliary update cost at most `u` imply

\[
n\le H(b,u),\qquad b\ge\lceil\log_2 n\rceil.                 \tag{1}
\]

Conversely, for every `n,b,u` with `n≥1`, `b,u≥0`, and `n≤H(b,u)`, there is an
exact comparator design with `b` auxiliary binary cells and insertion/deletion
cost at most `u`. Its named-position readings inspect at most `b` cells. Thus
(1), with reading cost unrestricted, is a sharp storage/update requirement.

**Proof of necessity.** Fix any reachable auxiliary state `c` at source `z`.
For every named position `i`, `up_i` is enabled and its target is `1`. Run that
edit from this same state `c`. Let the resulting auxiliary string be `d_i`.
Exact resumption forces the `n` strings `d_i` to be distinct: at the common
target `1`, equal strings would have to decode to distinct sources `e_i,e_j`.
An update changing at most `u` binary cells can reach only a string at Hamming
distance at most `u` from `c`. There are exactly `H(b,u)` such strings, because
distance `j` is specified by the set of `j` flipped addresses. Therefore
`n≤H(b,u)≤2^b`. The proof permits arbitrary history-dependent encodings at both
targets. In particular, residual information at source `z` does not evade it:
the argument starts at any one reachable residual state. ∎

**Proof of attainability.** Use auxiliary zero at source `z`. Choose any `n`
distinct binary strings of weight at most `u` as the codes for the `e_i`.
Insertion writes its assigned code; deletion resets to zero. Each changes at
most `u` cells. The current target distinguishes `z` from a singleton assigned
the zero code. Equality with the publicly assigned code for `i` answers the
named bit query after at most `b` probes. The code assignment can be generated
by enumerating supports in increasing size and then lexicographic order; no
state-dependent table or selected index is stored. ∎

For example, update cost `u=1` alone permits `n=b+1`: assign the zero string and
the `b` unit vectors to the singleton sources. This does **not** give one-probe
readings: distinguishing the singleton assigned zero from all unit-vector
codes requires all `b` probes. Therefore the stronger implication
“one-cell updates require at least `n` auxiliary cells” is false.

### Theorem 7.2: sharp endpoints involving all three resources

For every `m≥2`, put `n=2^m`. Two achievable triples `(b,t,u)` are

\[
\text{packed}=(m,m,m),\qquad \text{direct}=(n,1,1).             \tag{2}
\]

Both are Pareto-optimal within the stated comparator. The total update triples
are `(m,m,m+1)` and `(n,1,2)` when the last coordinate counts the target cell too.

**Minimum retention forces both reading and update costs.** Suppose `b=m`.
At target `1`, each of the `n` singleton sources must admit at least one code,
and distinct sources cannot admit the same code. There are exactly `2^m=n`
codes. Consequently, every singleton has exactly one code and all bit strings
are used. This conclusion removes any possible extra history-dependent choice
at target `1`; it was not an assumption about the design.

Fix the positive execution of a query “is bit `i` equal to `1`?” on the unique
code of `e_i`. If it does not inspect some cell `a`, flip that cell. The modified
string is the unique code of another singleton `e_j`. The adaptive query sees
the same answers at every inspected address, follows the same execution, and
incorrectly returns `1`. Thus its positive execution must inspect all `m`
cells and `t≥m`.

For updates, fix any reachable zero-source memory string `c`. Because every
`m`-bit string codes a singleton, the bitwise complement of `c` codes some
`e_i`. Its enabled insertion changes all `m` auxiliary cells. Therefore
`u≥m`. Equivalently, (1) gives the same conclusion because
`H(m,m-1)=2^m-1<n`.

**Attainability of the packed endpoint.** Store the binary index of the unique
occupied position in `m` cells when `k=1`; use the all-zero auxiliary string
when `k=0`. A named-bit query compares the stored bits with the binary index of
the queried position, stopping at a mismatch. A positive answer uses exactly
`m` probes. Insertion writes the requested index, and deletion clears the
cells. Every edit changes at most `m` cells and an index whose bits are all `1`
attains that maximum. No current-index copy or decoded word is retained.

**One-probe readings force the direct endpoint's storage.** Every position bit
is nonconstant on the singleton fibre. A one-probe binary reading chooses an
address using only public data, then returns either that bit or its negation;
the other two Boolean functions would be constant. Two different position
queries cannot choose the same address unless their predicates are equal or
complements. They are unequal, since `e_i` distinguishes bits `i,j`. They are
not complements when `n≥3`, since a third singleton makes both zero.
Consequently all `n` queries require distinct addresses and `b≥n`.

Store the actual `n` source bits to attain this bound: read bit `i` from address
`i`, and insertion/deletion changes that one address. Hence `(n,1,1)` is
attained. Every named bit is nonconstant, so `t≥1`; and from a fixed zero-source
memory at least two distinct singleton successors must be distinguishable, so
some insertion changes a cell and `u≥1`.

**Pareto claim.** Any design weakly improving `(m,m,m)` must have `b≤m`.
Counting forces equality, and the preceding argument then forces `t,u≥m`.
Any design weakly improving `(n,1,1)` must have `t≤1`. The one-probe lower bound
forces `b≥n`, while nonconstancy and distinguishable updates force `t,u≥1`.
Neither endpoint can be strictly improved in any coordinate without worsening
another coordinate. The theorem does not assert that these are the only
Pareto-optimal triples or that the feasible region between them is classified. ∎

### A further reading bound

For the singleton workload, every exact deterministic design also satisfies

\[
n\le H(b,t).                                                \tag{3}
\]

Choose one valid code `c_i` for each singleton. Follow the positive execution
of query `i` on `c_i`. Its inspected addresses and returned bits give a
conjunction of at most `t` literals that is true on `c_i` and false on every
other `c_j`; otherwise that other source follows the same adaptive execution.
Replace a positive literal at address `a` by `X_a` and a negative literal by
`1-X_a`, and multiply. This gives a multilinear polynomial `P_i` of degree at
most `t` with `P_i(c_j)=1` exactly when `i=j`. These polynomials are linearly
independent: evaluating a vanishing linear combination at `c_j` isolates its
`j`th coefficient. Multilinear polynomials of degree at most `t` have the
`H(b,t)` monomials indexed by address subsets of size at most `t` as a basis.
This proves (3). No external dimension theorem beyond this explicit basis is
needed. The one-probe argument above is stronger than (3), which gives only
`n≤b+1` when `t=1`.

### Fixed-weight fibres and full-family realizations

For every `n≥3` and `1≤k<n`, exact named-coordinate readings on the full
fixed-weight fibre

\[
F_{n,k}=\{x\in\{0,1\}^n:\sum_i x_i=k\}
\]

have the following bounds in the same binary-cell observation model:

\[
b\ge\lceil\log_2\binom nk\rceil
\quad\text{for exact resumption},\qquad
t\le1\Longrightarrow b\ge n.                              \tag{4}
\]

The counting bound follows because distinct words in the common target fibre
need distinct auxiliary states. For the one-probe bound, bits `i,j` are unequal
as predicates: choose a word with bit `i=1,j=0`. They are not complements:
if `k≤n-2`, choose a word with both zero; if `k≥2`, choose one with both one.
At least one of these cases holds for every allowed `n,k`. The distinct-address
argument therefore applies unchanged. The exceptional fibre `n=2,k=1` needs
one bit, since its two coordinate predicates are complements.

The direct design extends to all binary words using `n` position cells. Its
coordinate reading costs one probe and a successful nonidentity local edit
changes one auxiliary cell. A separately stored binary target count costs
`ceil(log2(n+1))` cells; a general increment/decrement may change several of
those cells, whereas on the star workload it changes exactly one.

A compact full-family design stores the lexicographic rank of the selected
word in its fixed-weight fibre, using

\[
B(n,k)=\lceil\log_2\binom nk\rceil
\]

variable auxiliary bits. One can reserve `max_k B(n,k)` addresses and fix the
unused suffix to zero. At a fixed target, that suffix carries no additional
source information. A fixed global allocation is distinguished from the
target-dependent number of variable bits; no source-dependent allocation or
address map is free.

Lexicographic rank and unrank require no table of full words. At position `i`,
with `r` ones left and `n-i-1` later positions, the number of completions after
choosing zero is `binom(n-i-1,r)`. Ranking adds this number when the actual bit
is one. Unranking compares the remaining rank with this number to select zero
or one, subtracting the number in the latter case. Induction on the remaining
positions proves that these are inverse procedures and exhaust precisely
`0,...,binom(n,k)-1`.

A named-coordinate query may inspect all `B(n,k)` rank bits and then unrank.
A local edit may unrank, perform the edit, rerank, and overwrite the padded
prefix. Its auxiliary change count is at most
`max(B(n,k),B(n,k'))`. This does not claim a bound on arithmetic time or on the
edit's internal reading cost. At the star, a binary index is a fixed relabelling
of lexicographic singleton rank, and either ordering attains the packed
endpoint. The chosen ordering is a design convention, not a fact forced by the
histogram.
For all targets the fixed allocation is \(B_{\max}=\max_k B(n,k)\). On the restricted star workload its suffix is constantly zero and may be omitted, leaving the \(m\)-cell bank used in Theorem 7.2. The target-dependent \(B(n,k)\) bound is not a claim that the all-target allocation itself shrinks.


If only the count is requested, no position observations or edits are allowed,
and original-source resumption is not required, zero auxiliary bits suffice.
That is a different task specification. If the source is retained but the
current target pane makes only target readings, it can hide the retained bank;
the bank remains part of `b`.

### Alphabet and geometry caveats

For a fixed alphabet of size `q≥2`, with one symbol inspected or changed per
cell, the update bound is

\[
n\le\sum_{j=0}^{\min(b,u)}\binom bj(q-1)^j.
\]

At `n=q^m` and `b=m`, the full-alphabet-cube argument again forces `t≥m` and
`u≥m` cells. Storage capacity is `b log2(q)` bits; a per-cell fixed binary
implementation can use `b ceil(log2(q))` bits.

For singleton membership with `n>q`, the sharp one-probe requirement is
`b≥ceil(n/(q-1))`. Indeed, if one cell answers `r` named-membership queries,
each of their singleton sources requires a different accepting symbol. Since
`n>q≥r`, another singleton must make every one of those queries false and
requires an additional rejecting symbol. Thus `r≤q-1`. Partitioning positions
into groups of at most `q-1` and using symbol zero for “selected position not in
this group” attains the bound, with one changed cell per star edit. For
`2≤n≤q`, one cell can encode the singleton directly. For `n=1`, the target
already determines the source.

An unbounded-alphabet cell or an uncharged exact coordinate can encode the
entire selected index. It can give one-probe membership and one-cell changes
with `log2(n)` bits of information. Thus the binary-cell theorem must not be
stated as a theorem about arbitrary glyphs, unbounded precision coordinates,
human eye movements, or the engineering size of an HTML file.

### Executable checks and scope

`resources.py` implements rank/unrank, the two state machines, Hamming-ball
constructions, positive-query certificate checks, resource measurements, and
SVG exports of the actual cells. The machines retain only their target bit and
auxiliary cells; `n`, the chosen scheme, and its derived width are static.
The SVG export is a snapshot artifact, not an extra live store claimed to be
free by the comparator. Static labels and cell placement depend on `n` and the
scheme, never on the selected position. In particular, the packed diagram has
no extra label revealing the selected index.

`test_resources.py` independently enumerates lexicographic fibres through
`n=8`, checks every selected singleton and every coordinate for the measured
endpoints through `n=64`, checks all `24` permutations of the two-bit cube as
minimal codes, checks Hamming-ball attainability, and checks fixed-weight
predicate separation. These are finite executable controls. The displayed
proofs establish the unbounded-family and all-design claims.

Useful commands, from `q118/`:

```sh
python -m unittest -v test_resources
python resources.py --output examples/resource-report.json --svg-dir examples
```

## 8. A non-product projection, symmetry, and witness identity

### 8.1 The mathematical input

Let \(U=\{1,2,3\}\), and define

\[
V=\{S:\varnothing\ne S\subseteq U\},\qquad
W=\{(S,i):S\in V,\ i\in S\},\qquad p(S,i)=S.
\]

There are seven targets and twelve witnesses: each of the three possible chosen elements belongs to four nonempty subsets. The fibre over \(S\) has size \(|S|\). Since these sizes are \(1,2,3\), no bijection \(W\cong V\times C\) can commute with projection for a single fixed set \(C\).

The source reading is the named choice \(d(S,i)=i\). Target readings give cardinality and membership of each named element. Named source command “choose \(j\)” is defined exactly when \(j\in S\), and sends \((S,i)\) to \((S,j)\).

A retargeting request to \(T\) permits:

\[
\Lambda((S,i),T)=
\begin{cases}
\{(T,i)\},&i\in T,\\
\{(T,j):j\in T\},&i\notin T.
\end{cases}                                               \tag{8.1}
\]

This is supplied as an ordinary finite authorized-pair table. The generic finite compiler is unaware of subset syntax. It generates the same row, port, fibre-card, candidate-list, and preservation-vector grammar used for the five-state control.

The target pane can read \(S\) and its native readings. It can report the possible named choices as exactly \(S\). It can infer an actual named choice only for singleton \(S\), unless a selected witness or additional choice is supplied.

### 8.2 Three required request outcomes

| Selected witness | Requested target | Authorized successors | Preservation |
|---|---|---|---|
| \((\{1\},1)\) | \(\{2,3\}\) | \((\{2,3\},2)\), \((\{2,3\},3)\) | Every lift loses choice \(1\); ambiguity remains |
| \((\{1,2\},1)\) | \(\{1,3\}\) | \((\{1,3\},1)\) | Unique and preserving |
| \((\{1\},1)\) | \(\{2\}\) | \((\{2\},2)\) | Unique but necessarily losing |

The generator also tests an empty lift relation and an explicitly chosen member of the ambiguous pair. It does not confuse “unique” with “preserving,” and it does not treat a remembered old choice as the choice of the new witness.

### 8.3 Exact equivariant-selection criterion

Let a finite group \(G\) act on the entire mathematical brief, including commands, reading names and values, and any supplied policy. Write \(x\) for all information available to a particular request. For a selected-source request, this includes its source witness, relation name, and requested target. Let \(H=G_x\) be the subgroup fixing that information.

Assume the eligible-set assignment is equivariant:

\[
\Lambda(gx)=g\Lambda(x).
\]

**Theorem 8.1.** An equivariant deterministic selector on a request orbit exists exactly when \(\Lambda(x)\) has an \(H\)-fixed element.

**Proof.** If \(f\) is equivariant and \(h\in H\), then

\[
hf(x)=f(hx)=f(x).
\]

Thus \(f(x)\) must be fixed by every \(h\in H\). Conversely, let \(z\in\Lambda(x)\) be fixed by \(H\). Define \(f(gx)=gz\). If \(g_1x=g_2x\), then \(g_2^{-1}g_1\in H\), so \(g_1z=g_2z\); hence the definition is well defined. Equivariance and eligibility follow immediately. For finitely many request orbits, make this construction on each orbit. \(\square\)

In the first row of the table, the transposition \((2\ 3)\) fixes the selected source, requested target, and relation, but exchanges the only two lifts. Neither lift is fixed. The output therefore gives the represented two-element lift set and a no-equivariant-selector certificate.

In the second row, the sole eligible lift is fixed by the request stabilizer. Unique selection is equivariant. The implementation checks both behaviours, including exact witness identities.

A “choose the least label” policy can resolve the first case only after an order or policy is added to the input. That addition can destroy the old symmetry. The parser accordingly rejects a declared automorphism that fails to preserve a supplied policy. It does not retain the old symmetry group while pretending that an asymmetric policy is equivariant.

The group action on the full pointed-subset input is induced by permutations of \(U\). The reproducible checks compare the eligible sets and unique selected identities over all six permutations, all twelve selected witnesses, and all seven requested targets: \(6\cdot12\cdot7=504\) requests. They also transport the brief to unrelated names and reverse its serialization order.

### 8.4 What is invariant and what is chosen

The following are transported by permitted relabellings:

- truth values of descent and enabledness claims;
- the complete possible-value and eligible-lift sets;
- complete actual and possible execution families;
- preservation vectors after transporting reading names;
- existence or nonexistence of compatible traces;
- the stabilizer fixed-point obstruction.

A particular first-in-list sample, counterexample pair, row order, column order, or leftmost mark is a chosen convention. Transporting the list order transports that exhibition. Reordering the same mathematical input may select a different valid example or counterexample. The theorem promises semantic invariance and certificate validity, not a unique canonical representative or invariant pixel placement.

### 8.5 A forced failure of the third lens law

This example also prevents an unwarranted lens claim. Let \(u(w,T)\) be any deterministic choice satisfying (8.1). Starting at \(w=(\{1\},1)\),

\[
u(w,\{2\})=(\{2\},2)
\]

and then

\[
u(u(w,\{2\}),\{1,2\})=(\{1,2\},2).
\]

The direct request instead has the unique successor

\[
u(w,\{1,2\})=(\{1,2\},1).
\]

Consequently

\[
u(u(w,T),R)=u(w,R)
\]

fails for every policy obeying this authorized relation. All choices in the displayed calculation are forced, so no tie-breaking convention repairs the failure.

The construction still gives source-target consistency and actual chosen-witness updates. It does not claim that a two-step history can be forgotten.

## 9. Relation to the stated baselines and stronger promises

### 9.1 Finite fibres, descent, and stable quotients

The finite fibre and partial-edit baseline is described in [Q54]. Kernel descent and enrichment are described in [Q103]. This construction uses those semantic principles: fibre membership determines possible source readings, kernel inclusion decides exact descent, and stable refinement decides which deterministic future distinctions can be forgotten. The proofs needed here are given in §§2–3.

What is added is a concrete design decision: generate the source-reading cells, target grouping, visible edit ports, actual/possible execution records, retained-choice channel, and explicit lift-selection controls. For the required infinite family, replace a separately tabulated fibre at every size with the local-history/quota grammar. Then charge the chosen cell encodings jointly for retention, reading, and edits.

Powerset propagation is sound when it carries the same surviving states forward. The source-indexed execution construction retains the stronger provenance needed to distinguish an exhibited possible source from the learner's previously chosen one.

### 9.2 Constant complements

A complement \(c\) to \(p\) makes the map

\[
w\longmapsto(p(w),c(w))
\]

injective. Bancilhon and Spyratos formulate complements and updates that keep a chosen complement fixed; their treatment distinguishes the choice of complement from the projection alone [BS, §§4–7].

The exact-witness fibre rank of §5 is such a complement. Its image is generally a proper subset

\[
R=\{(p(w),c(w)):w\in W\}\subseteq V\times C.
\]

Keeping \(c(w)\) fixed during an arbitrary target change is possible only if the desired pair remains in \(R\), and it satisfies the present task only if its decoded successor also belongs to the authorized-lift relation. Exact recovery therefore does not imply that every target update has a constant-complement translation.

The new design decision is how that complement is visibly or invisibly stored and accessed. An information-optimal code can have different reading and update costs from a direct position display, as §7 proves.

### 9.3 Lens laws

For a total update \(u:W\times V\to W\) with view \(p\), the usual laws are

\[
p(u(w,v))=v \quad\text{(PutGet)},
\]

\[
u(w,p(w))=w \quad\text{(GetPut)},
\]

\[
u(u(w,v),v')=u(w,v') \quad\text{(PutPut)}.
\]

The distinction between the first two laws and the additional third law appears in the authors' lens development [F, §3]; the pinned project treatment states the total-product characterization and request-stabilizer obstruction [Q73].

For completeness, the needed total-product argument is short. Fix \(v_*\in V\), let \(C=p^{-1}(v_*)\), and set

\[
\Phi(w)=(p(w),u(w,v_*)),\qquad
\Psi(v,c)=u(c,v).
\]

PutGet makes the second coordinate of \(\Phi(w)\) lie in \(C\). PutPut and GetPut give

\[
\Psi(\Phi(w))
=u(u(w,v_*),p(w))
=u(w,p(w))=w,
\]

and, for \(c\in C\),

\[
\Phi(\Psi(v,c))
=(v,u(u(c,v),v_*))
=(v,u(c,v_*))=(v,c).
\]

Thus all three total laws imply a bijection \(W\cong V\times C\) commuting with projection. Conversely, under such a bijection, update the \(V\)-coordinate and keep the \(C\)-coordinate fixed; direct substitution proves all three laws.

For finite nonempty sets this requires equal fibre sizes. The pointed-subset example violates that requirement and exhibits a specific forced PutPut failure. The general construction therefore returns a relation or explicit choice where appropriate, rather than asserting an unavailable total three-law lens.

### 9.4 Equal observed kernels

For maps \(f:X\to D\) and \(g:X\to E\), a function \(\ell:f(X)\to g(X)\) with \(g=\ell f\) exists exactly when \(\ker f\subseteq\ker g\). Functions both ways that recover each displayed value exist exactly when the kernels are equal. In that case the induced functions on the images are inverse. This is the precise correspondence used in [EQ, Theorem 11.1].

The selected-witness pane and pure target pane have different information:

\[
\ker(\operatorname{id}_W)\subseteq\ker p,
\]

with strict inclusion for a nontrivial fibre. A functional inverse from target alone is unavailable. An enriched target pane \((p,c)\) with an injective joint map restores equal kernels, but it must pay for \(c\). Alternatively, the interface keeps the source/target correspondence as the relation \(p(w)=v\), and displays a family of sources.

The finite reader optimization in [EQ] is explicitly relative to its declared template and primitive menu, and its implemented bidirectional pair class assumes equal kernels. The present resource lower bounds instead quantify over all encodings in the stated cell comparator, including arbitrary histories and layouts once their source-dependent information is charged.

### 9.5 Obstructions to stronger conclusions

The following statements are false without additional hypotheses:

| Stronger promise | Precise obstruction | Obtained result |
|---|---|---|
| Independently compose existential projected edges | The five-state control has adjacent edges but no compatible source history | Source-indexed traces and quota paths |
| Recover a selected witness from a target-only value | Several selected witnesses have the same target | Exact complement bound (5.1) |
| Select an authorized lift deterministically and equivariantly in every case | A request stabilizer can have no fixed eligible lift | Theorem 8.1, represented sets, or explicit extra choice |
| Retain every named value through every authorized change | Every eligible successor can change that value | Visible unavoidable-loss certificate |
| Every surjection has a total update obeying all three lens laws | Such an update forces a product with equal finite fibres | Relational updates and the exact product criterion |
| Information-optimal retention also gives optimal reads and edits | Minimum-width singleton codes exhaust the binary cube | The two sharp endpoints in Theorem 7.2 |
| The exact bit-cell lower bound holds for arbitrary glyph alphabets or coordinates | An uncharged unbounded symbol can encode an entire index | Explicit binary/fixed-alphabet comparator |
| One geometry is forced or preferred by the mathematical data | Layout and coding orders are absent from the brief; symmetries can exchange choices | Disclosed conventions and semantic invariance |

The resource theorem is not a classification of the entire three-dimensional Pareto frontier. The request asks for at least one sharp requirement or unavoidable tradeoff under a comparator; §§7.1–7.2 provide both. No unproved completeness claim about all visual languages or human preferences is used to close an obligation.

## 10. Runnable deliverable and independent verification

### 10.1 Files

The archive is a complete Python-standard-library implementation. Node.js is used by JavaScript semantic and DOM-event tests; the generated interfaces need no server or network access.

| File | Role |
|---|---|
| **synth.py** | Finite construction; task quotient; complete traces; lift/preservation/symmetry decisions; uniform quota compiler; general and binary rank/unrank; CLI |
| **semantic_checker.py** | Standalone semantic checker with no imports from the generator or renderer |
| **render.py** | Explicit-atlas and uniform-family HTML renderer |
| **renderer_helpers.js** | Browser interactions using emitted visible semantic data |
| **resources.py** | Actual binary-cell state machines, rank checks, sharp-bound constructions, measured costs, SVG cell drawings |
| **examples.py** | Declarative required controls and seed examples |
| **run_all.py** | Complete rebuild, full tests, deterministic output comparison, isolated checker execution, and resource measurements |
| **test_*.py** | Semantic, adversarial-certificate, interaction, resource, and complete-reproduction tests |
| **inputs/** | Complete example input JSON files |
| **outputs/** | Generated JSON certificates, HTML interfaces, resource report, and SVG cell diagrams |
| **workbench.html** | Standalone combined interactive demonstration |
| **VERIFICATION.json** | Exact test/check counts and control results from the recorded final run |
| **generated-sha256.json** | Hashes of regenerated input/output artifacts |

The generator branches only on the declared finite versus uniform input grammar. It has no branch for the five-state names, binary state names, or pointed-subset names.

### 10.2 Commands

After extracting the archive, run these commands from its **q118** directory:

~~~sh
python3 run_all.py
~~~

To generate and independently check one supplied brief:

~~~sh
python3 synth.py inputs/nonproduct.json -o nonproduct.generated.json
python3 semantic_checker.py nonproduct.generated.json
python3 render.py nonproduct.generated.json -o nonproduct.generated.html
~~~

For the uniform seed:

~~~sh
python3 synth.py inputs/binary-large.json -o binary-large.generated.json
python3 semantic_checker.py binary-large.generated.json
python3 render.py binary-large.generated.json -o binary-large.generated.html
~~~

To measure the two cell designs:

~~~sh
python3 resources.py --output resource-report.json --svg-dir cell-diagrams
~~~

No code fragment must be completed before these commands run.

### 10.3 Independent checker design

The checker consumes the raw brief and emitted artifact. It does not import or call the producer's construction functions.

For finite input it directly executes each origin, checks every reading and edit mark, verifies refusal pairs, recomputes eligible lift sets and preservation vectors, and computes the stable equivalence by deleting invalid pairs. The producer instead refines blocks.

For uniform input it independently simulates each local initial state, derives each candidate set, and validates every quota layer using projected-label multiplicities. On sizes satisfying \(|A|^n\le100000\), it additionally enumerates all words and directly executes them. Above that explicit cap it reports that enumeration was not performed and checks the complete certificates algebraically.

The checker validates first failure separately from requested mismatch, and validates that the provided sample is the actual execution from its declared initial word. It also checks all emitted counts, local histories, possible initial-position states, and visible source/target marks.

The tests deliberately corrupt candidate sets, quota layers, counts, sample origins, edit ports, first-failure records, descent verdicts, retention vectors, symmetry stabilizers, and memory-bound annotations. The checker rejects these corrupted claims.

The complete-reproduction command also copies only the checker and generated certificate files into a fresh directory and runs Python with isolated imports. Neither generator nor renderer is available there.

### 10.4 What the resource measurements do and do not count

The resource programs implement the abstract cell comparator exactly: only their target bit and auxiliary bit bank depend on the selected source. They do not retain a second decoded word or selected index. Their SVGs show those cells at state-independent addresses.

The reference browser interface intentionally displays redundant semantic evidence and may retain both a suspended source and a newly adopted example. Its native browser heap, JSON archive size, and full-screen redraw cost are not claimed to attain the sharp cell bounds. The interface discloses these records. The theorem's realizable optimal schemes are the separate cell-state implementations, using the same input-derived coding/position choices.

Static all-state transition legends depend on the supplied mathematical brief, not on the current witness. They are explicit visible preprocessing, whose size is counted in §3.6 or §6.7. They are not hidden witness-dependent channels.

### 10.5 Graphical validation boundary

The interface semantics are exercised by Node tests and DOM mount/event tests, including pause/resume, example selection, selected-position edits, and a unique losing lift that cannot apply before the user presses its apply control. Generated HTML is self-contained and large integer readings/counts are preserved exactly.

A graphical browser executable was unavailable in the execution environment, so no pixel-layout or screenshot verification is claimed. The exact resource SVGs are generated from fixed-coordinate cell specifications. This limitation concerns browser layout inspection; the generator, independent semantic checker, interaction tests, and proofs do not depend on a graphical browser.

### 10.6 Recorded final verification

The final complete run of **python3 run_all.py** returned **passed**:

| Check | Recorded result |
|---|---|
| Full automated suite | 92 passed; 0 failures; 0 errors; 0 skipped |
| Generated example specifications | 9 |
| Independent semantic assertions on emitted examples | 17,701 |
| Checker copied and run without producer/renderer | Passed for all 9 certificate files |
| JSON and HTML regeneration | Byte-identical on the repeated builds |
| Non-product relabelling/request cases | 504 passed; group order 6 |
| Unrelated state names and reversed input order | Passed |
| Resource rank/unrank oracle | 510 binary words, all weights, lengths 1 through 8 |
| Measured Pareto endpoints | n = 4, 8, 16, 32, 64 |
| Random finite-system integration | 40 generated systems |
| Random uniform integration | 40 seeds; 80 requested/unrequested previews |
| Long finite-sequence control | 2,000 named-position edits |

For the 64-position control, the initial histogram is (32,32). The full word set has **18,446,744,073,709,551,616** elements, and the initial fibre has **1,832,624,140,942,590,534** elements. The generated compatible family has **465,428,353,255,261,088** original words. Its first-failure family sizes are **916,312,070,471,295,267**, **450,883,717,216,034,179**, **0**, and **0**. Their sum with the successful count equals the initial-fibre count. The checker validated the quota certificates for this case; it did not enumerate the full word set.

The exact records are in **VERIFICATION.json** and **outputs/resource-report.json**. The universal theorems are established by their proofs; these finite results verify the supplied programs and controls.

## 11. Requirement audit

| Request obligation | Resolution |
|---|---|
| Derive marks and correspondence from distinct mathematical kinds | Finite semantic rows/cards/ports in §3; position/legend/histogram/quota grammar in §6 |
| Identify target-only readings versus retained choices versus families | Descent theorem (2.1), complement theorem (5.1), explicit possible-value and execution families |
| Preserve the actual chosen witness across a passive round trip | Explicit active/suspended records and exact fibre code |
| Transport each possible source along the whole sequence | Original-source induction in Theorem 3.2; local-history bijection in Theorem 6.1 |
| Include first-disabled-step outcomes | Tagged finite failures; disjoint quota families and identity (6.3) |
| Return a source for a compatible requested trace | Source execution certificate and accepting quota-path reconstruction |
| Certify incompatible traces or refused inferences | Two-source conflicts, per-origin failure/mismatch evidence, local-history/quota zero certificate |
| Respect exactly the authorized lift relation | Equation (2.2), visible eligible lists, explicit choice/policy controls |
| Expose impossible named-choice preservation | Per-lift preservation vectors, forced loss, and separate simultaneous-preservation test |
| Distinguish an example from recovery of the original choice | Separate labelled roles and tested suspended-original resumption |
| Work from a finite seed for every word length | Theorem 6.1, uniform algorithms and bounds, general fibre rank/unrank |
| Avoid tabulating each size as the actual construction | Local simulation plus quota DP; enumeration used only as small-case oracle |
| Establish joint retention/read/edit result over all comparator designs | Sharp Hamming-ball bound and two nondominated endpoints in §7 |
| Count coordinates, layout, caches, selection records, hidden memory | Comparator clauses in §7 and explicit implementation accounting in §10.4 |
| Show task changes that alter necessary retained information | Count-only versus named-position/exact-resumption controls in §5 |
| Demonstrate a non-product projection | Pointed nonempty subsets with fibre sizes \(1,2,3\), §8 |
| Test relabelling, no-fixed-lift ambiguity, and a unique lift | Theorem 8.1, the request table, and 504 checked permutation/request cases |
| Compare finite fibre, descent, lens, and equal-kernel baselines | §9, with the additional design decisions and exact scope distinguished |
| State chosen conventions versus forced facts | §3.1, generated convention records, and §8.4 |
| Supply complete runnable generator and independent checker | §10 and the archive |
| Avoid an opaque identifier plus unrestricted hidden reader | Visible reading/transition/lift atlases; uniform local legend; literal cell-probe resource readers |

Every positive claim in this audit is either proved in the cited section or checked by the named runnable implementation. The stronger claims rejected in §9.5 are resolved by explicit obstructions; they are not left as assumed capabilities.

## References

**[BS]** François Bancilhon and Nicolas Spyratos, *Update Semantics of Relational Views*, ACM Transactions on Database Systems 6(4), 557–575 (1981). [DOI](https://doi.org/10.1145/319628.319634). [Full paper](https://pages.cs.wisc.edu/~jhuang/qual/update-semantics-of-views.pdf). Relevant portions: definitions and complements in §4, constant-complement translation in §5, choice of complement in §6, and correspondence theorem in §7.

**[F]** J. Nathan Foster, Michael B. Greenwald, Jonathan T. Moore, Benjamin C. Pierce, and Alan Schmitt, *Combinators for Bidirectional Tree Transformations: A Linguistic Approach to the View-Update Problem*, ACM TOPLAS 29(3), Article 17 (2007). [DOI](https://doi.org/10.1145/1232420.1232424). The foundational definitions and distinction between GetPut/PutGet and the additional PutPut law are also directly available in the authors' earlier technical report, *A Language for Bi-Directional Tree Transformations*, revised 2004, §3.1. [Technical-report text](https://www.cs.tufts.edu/comp/150FP/archive/benjamin-pierce/lenses-full.pdf).

**[Q54]** Anthony Hart, *Q54 · Generating diagrams and certified geometric inferences by residual refinement*, pinned project source at commit 720a021. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/archive/docs/research/addressed/Q54.md).

**[Q103]** Anthony Hart, *Q103 · Certified Interactive Diagram Synthesis & Automated Defect Repair*, pinned project source at commit 720a021. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/archive/docs/research/addressed/Q103.md).

**[Q73]** Anthony Hart, *Q73 · Certified Bidirectional Multi-View Lenses, Coupled Law Absorption, and Causal Cross-View Highlighting*, pinned project source at commit 720a021. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/archive/docs/research/addressed/Q73.md).

**[EQ]** Anthony Hart, *Task-conditioned synthesis and reader-driven medium selection*, proof document, pinned project source at commit 720a021. Relevant portions: deterministic correspondence in §11, flattening obstruction in §12, finite synthesis scope in §14, and renaming in §15. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/720a021/tools/engines/task_carrier_synthesis/PROOFS.md).
