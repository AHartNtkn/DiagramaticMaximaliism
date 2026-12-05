# Q191-request-02: a working witness geometry derived from compact laws

## Result

The constructive principle is: **derive the finite information that must cross a cut, make the locally admissible boundary fillings into geometric tiles, and prove that gluing tiles is equivalent to executing the native laws.** Preserve the complete relation between native actions and results. A later question then fixes some labels and asks the reader to complete, compose, or obstruct a threading.

This report implements that principle for a precise domain: finite programs of translated bit flips, sequential composition, and delayed echoes, acting on cyclic binary registers of arbitrary positive length. The compiler derives the action, boundary memory, tile graph, native readback, and seam condition from the program. Neither a register length nor a target is supplied during construction. A second designer applied the frozen method to a previously unprocessed native program; another reader subsequently chose lengths, initial states, targets, compositions, and minimum-word questions.

The delivered model preserves every parity selection of native commands. It also gives an exact description and a bounded enumerator for all ordered command histories. The reader can apply selections forward, compose them, recover all selections for a target, find a shortest native command word, or inspect a complete obstruction.

One independently chosen composition has **256 distinct selections**, including a unique minimum-weight selection that yields a native word of **two commands**. Its initially composed word uses eight commands, and the prepared symbolic solver's default particular solution uses four. Moving one marker in the source program by one address changes the derived memory from seven bits to eight and changes the exceptional register lengths from multiples of 127 to multiples of 17. These are consequences of the laws, not extrapolations from tested sizes. [Evidence: the frozen questions, complete readings, and concise summary.](evidence/reading-summary.json)

The scope is conditional and checkable. The mathematical construction works for every finite local span and every positive register length. The delivered materialized-graph prototype admits span at most eight, with additional explicit parser and normalization limits. It does not claim to discover an effective complete geometry for every arbitrary mathematical presentation. Section 11 proves why that unrestricted promise is impossible and identifies the additional premise used here.

## 1. What this adds to the starting project

The linked [models-and-linked-views document at 28d9e1b](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/28d9e1b/docs/toolkit/models-and-linked-views.md) starts its group model with a designated abelian quotient and its function model with a designated observation interface. Its chart construction starts from permitted tuple tables. Those are useful contracts, but they already supply substantial semantic interpretation. The linked [parametric-zoom document at 24f22dd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/tools/engines/parametric_zoom/README.md) explicitly supplies schematic rule families and distinguishes those rules from evidence at preview sizes.

Here the source supplies only executable native laws in a restricted language. The adapter must establish, by structural induction, that those laws induce a finite translation-invariant XOR action. It must then derive the required memory and the exact relation between memory, native commands, and target bits. The reader receives the resulting graph, without the source program or its normalized coefficients.

Cyclic addresses are already part of the native semantics. This construction does not claim to discover a circle. The derived geometry is a different space: boundary words and their admissible local transitions, whose rooted closed paths denote complete command selections. Its boundary-memory width, vertex count, labelled arcs, and seam behavior are derived from the laws.

The underlying mathematical technique is a finite-memory constraint graph, also described as a labelled de Bruijn graph or a cyclic trellis. This is an application and explicit synthesis procedure, not a claim to have invented those mathematical techniques. Sutner gives the primary connection between local cellular-automaton rules, labelled de Bruijn graphs, and predecessor paths: [De Bruijn Graphs and Linear Cellular Automata, 1991](https://wpmedia.wolfram.com/sites/13/2018/02/05-1-3.pdf). The proofs below establish the precise native-command, alignment, cyclic-boundary, and witness guarantees required here.

## 2. Starting specification and effective access

### 2.1 Native meaning

For any integer \(n\geq1\), a state is a function

$$
x:\mathbb Z/n\mathbb Z\longrightarrow\mathbb F_2.
$$

A native unit command, written \(\operatorname{press}(i)\), executes the source pulse program at address \(i\). It is a complete macro command; it need not be one primitive bit flip. Primitive flips use modular addresses.

The source language is:

~~~haskell
data Pulse
  = Flip Integer
  | Seq [Pulse]
  | Shift Integer Pulse
  | Echo Integer Pulse
~~~

Its semantics are exact:

| Program | Native execution at address \(i\) |
|---|---|
| \(\operatorname{Flip}(k)\) | Flip the bit at \(i+k\bmod n\). |
| \(\operatorname{Seq}[p_1,\ldots,p_m]\) | Execute the listed programs in their listed order at \(i\). An empty list does nothing. |
| \(\operatorname{Shift}(k,p)\) | Execute \(p\) at \(i+k\). |
| \(\operatorname{Echo}(k,p)\) | Execute \(p\) at \(i\), then execute \(p\) at \(i+k\). |

In particular, sequential macro composition adds effects by XOR. It is not composition of convolution operators. An echo happens to multiply the derived pulse polynomial by \(1+z^k\), but polynomial multiplication is not supplied as an unexplained interpretation of every composition.

The JSON grammar and complete resource contract are in [METHOD.md](METHOD.md). A source has a name, the family identifier, a pulse, and an optional description. It has no target, register length, matrix, transition table, witness coordinates, kernel, or drawing.

### 2.2 What is promised after delivery

The reader may subsequently choose:

- any positive finite \(n\);
- an initial state \(x\) and desired state \(y\);
- any finite selection or ordered history of native commands;
- two selections to compose;
- whether to recover one witness, all parity selections, or a shortest native macro word.

A parity selection is a vector \(u\in\mathbb F_2^n\): \(u_i=1\) means that command \(i\) is used an odd number of times. A native ordered history is a finite word over the alphabet \(\{0,\ldots,n-1\}\). These are distinct mathematical sets, related by the parity-of-counts map.

No geometric distance is claimed to equal native command length. Command length is read from edge labels, and a minimum is computed over the complete accepted family.

### 2.3 Checkable applicability and resource bounds

The compiler accepts only the stated grammar. It does not attempt to recognize arbitrary programs as linear. Its implementation admits:

- at most 4,096 syntax nodes and depth 64;
- integer literals of at most 256 bits;
- at most 4,096 surviving offsets at every normalization stage;
- at most 1,000,000 charged normalization operations;
- final offset span at most eight.

A limit violation is an explicit resource failure. It is not reported as unreachable, false, or mathematically impossible. No geometry is silently supplied for a source outside the contract.

The independent verifier uses a different, deliberately literal check: it expands the original primitive commands and replays the native AST. Its default budgets are 5,000,000 charged expansion steps and 50,000,000 native AST visits, exposed by `--max-expansion-work` and `--max-native-work`. A compact macro can normalize cheaply while having an enormous literal expansion. Such a source can satisfy the compiler's domain while exceeding this separate verification budget; the verifier then reports `resource_limit`, not a failed native theorem or an unreachable target. The induction below supplies the general semantic proof. The fresh sources satisfy both sets of implementation budgets.

The span-eight bound limits the displayed local graph to 256 boundary words and 512 arcs. It imposes no mathematical bound on the subsequent register length. The browser admits targets of at most 2,048 bits; the command-line reader admits larger finite inputs subject to available memory, time, and output space. These are physical restrictions on a run, not additional hypotheses in the all-\(n\) theorem.

All code uses Python's standard library, except the optional figure generator, which uses Matplotlib. The browser and Node reader use exact bits and BigInt for target alignment. The source's possibly large signed alignment is stored as a decimal string, avoiding floating-point integer rounding.

## 3. Deriving the action and the boundary memory

### 3.1 Recognition without expanding native states

For each program \(p\), compute a finite integer-offset set \(S(p)\). An offset belongs to the set exactly when its primitive flip multiplicity is odd:

$$
\begin{aligned}
S(\operatorname{Flip}(k))&=\{k\},\\
S(\operatorname{Seq}[p_1,\ldots,p_m])&=
 S(p_1)\triangle\cdots\triangle S(p_m),\\
S(\operatorname{Shift}(k,p))&=k+S(p),\\
S(\operatorname{Echo}(k,p))&=S(p)\triangle(k+S(p)).
\end{aligned}
$$

Here \(\triangle\) is symmetric difference. These equations are an algorithm, with the empty sequence interpreted as the empty set.

**Recognition lemma.** Executing \(p\) at \(i\) has the same final-state effect as the reduced sequence that flips \(i+s\bmod n\) once for every integer \(s\in S(p)\). This equality concerns the final state; the original macro retains its literal primitive-flip count.

**Proof.** A primitive flip gives the first clause. Two executions of the same primitive flip cancel, since \(a\oplus1\oplus1=a\). Sequential execution therefore adds flip multiplicities modulo two. Translation adds its offset to each addressed flip. An echo concatenates the original and translated executions. These are all syntax constructors, so structural induction proves the statement. Different integer offsets may coincide modulo \(n\); their repeated flips then cancel at that native address. One must not replace the offset set by an ordinary set of residues, because that would lose multiplicities modulo two. \(\square\)

For a parity selection \(u\), the resulting state change is therefore

$$
(L_nu)_j=\bigoplus_{s\in S}u_{j-s},
\qquad j\in\mathbb Z/n\mathbb Z.
\tag{1}
$$

Every index in (1) is interpreted modulo \(n\). The recognition lemma establishes this equation from native execution. It is not an extra input supplied by an expert.

The compiler performs finite offset algebra, not an expansion of the \(2^n\) native states or an \(n\times n\) action matrix. It records its syntax size, intermediate support sizes, charged operations, integer bit lengths, and the number of literal primitive flips per macro. The latter can be much larger than the surviving support.

### 3.2 Choosing a causal interface

Suppose \(S\ne\varnothing\). Set

$$
d=\min S,\qquad T=\{s-d:s\in S\},\qquad r=\max T.
$$

Both \(0\) and \(r\) belong to \(T\). At step \(i\), write

$$
h_i=(u_{i-r},\ldots,u_{i-1}),\qquad b_i=u_i.
$$

Then the target bit at the original address \(i+d\) is

$$
a_i=t_{i+d}
   =b_i\oplus\bigoplus_{\substack{q\in T\\q>0}}u_{i-q}.
\tag{2}
$$

The next boundary is

$$
h_{i+1}=(u_{i-r+1},\ldots,u_{i-1},b_i).
\tag{3}
$$

Equations (2) and (3) determine the interface. Earlier press bits have no remaining influence on future output after crossing this cut, while the listed \(r\) bits suffice.

The alignment \(d\) is essential. The tile at phase \(i\) reads target address \(i+d\bmod n\), and its emitted command remains \(\operatorname{press}(i)\). Normalizing the minimum offset without rotating the target would give wrong native witnesses.

### 3.3 Why the memory has mathematical content

The \(r\)-bit memory is necessary for an exact deterministic causal transducer on unrestricted streams in this scan orientation. This is a statement about distinguishable histories, not a lower bound requiring an explicit table of \(2^r\) records.

Take two different histories \(h=(u_{i-r},\ldots,u_{i-1})\), and set the next \(r\) press bits to zero. The resulting \(r\) target bits are an upper-triangular linear function of \(h\), with diagonal coefficient equal to the highest tap \(p_r=1\). For example, the last of these outputs depends on the last historical bit with coefficient one and on no earlier historical bit; proceeding backward recovers all of \(h\). Thus distinct histories yield distinct future target blocks.

Any deterministic transducer that identifies those histories would give identical future outputs under the same continuation, contradicting the native law. Consequently it must distinguish all \(2^r\) histories. A symbolic implementation needs only \(r\) stored bits to name one history. For a particular fixed cyclic \(n\), a smaller quotient may exist; the lower bound concerns the uniform open-stream interface used to build the family.

This provides a consequential law-to-geometry decision: cancellation determines whether any memory exists; the surviving extreme offsets determine its width; the surviving interior taps determine which target-colored arcs are admitted. The source author supplies none of these decisions as coordinates.

## 4. Constructing the spatial model

### 4.1 Tiles, incidence, and the seam

A tile has \(r\) left boundary ports and \(r\) right boundary ports. Each port carries an exact bit. It also has a target-color label \(a\) and a native press label \(b\). A filling is admitted exactly when (2) and (3) hold.

The compiler constructs a directed graph:

- vertices are the distinct \(r\)-bit boundary words;
- for each boundary word and \(b\in\{0,1\}\), there is one arc to the shifted boundary word;
- that arc carries the corresponding target bit from (2) and the press bit \(b\).

For a nonzero law there are \(2^r\) vertices and \(2^{r+1}\) arcs. Each vertex has exactly one outgoing arc of each target color, since the coefficient of \(b\) is one.

The geometric family is constructed by repeating this tile graph in successive layers. To instantiate length \(n\), join boundary \(n\) to boundary 0 by exact equality of the port words. Retain the initial phase and direction. Rotating a path is not an identification: it generally changes the native indexed selection.

An arc joins its declared endpoint vertices. A crossing between drawn lines is not a vertex. Distances, areas, slopes, and apparent pixel overlap have no additional semantics.

The local \(2^r\) expansion is explicit and charged. The symbolic tile relation is derived before that expansion; its proof does not enumerate native register states. The output is subsequently materialized to give a directly inspectable finite set of local alternatives.

### 4.2 Exact denotation

Let

$$
\mathcal R_n=\{(u,t)\in\mathbb F_2^n\times\mathbb F_2^n:L_nu=t\}.
$$

The model denotes this entire joint relation. It does not denote only one solution, one normal form, or one reachability invariant.

**Closed-threading theorem.** For a nonzero law and every \(n\geq1\), rooted closed length-\(n\) paths in the derived graph are in bijection with \(\mathcal R_n\). Along the path, the press labels read \(u_i\), and the target labels read \(t_{i+d}\). Section 4.3 establishes the corresponding bijection for the zero law separately.

**Proof, native selection to path.** Extend \(u\) periodically to all integer indices. Its preceding \(r\) bits define a unique boundary \(h_i\) at every phase. Equations (2) and (3) give the unique admitted arc for that native press. Periodicity gives \(h_n=h_0\). Equation (1) says the target labels are exactly the intended native effect with the recorded alignment.

**Proof, path to native selection.** Read the \(n\) press labels and repeat the closed path periodically in both directions. Equation (3) holds on every repeated tile, including the joined seam. Moving backward through \(r\) tiles shows that each port at phase \(i\) equals its designated preceding emitted bit. Thus the boundary is exactly \((u_{i-r},\ldots,u_{i-1})\). Substituting these equalities into (2) proves (1) at every native address.

These constructions are inverse: the press labels recover the selection, and the selection's periodic preceding bits recover the unique seed and every later boundary. The argument uses no inequality between \(n\) and \(r\). In particular, it remains valid when a register is shorter than the memory, when several offsets address the same native bit, and when repeated traversal is needed to determine all seed bits. \(\square\)

### 4.3 Degenerate laws

If \(S=\{d\}\), then \(r=0\). The graph has one empty boundary word; each target color selects the arc emitting the same press bit. Every target has exactly one selection, with the stored address alignment.

If \(S=\varnothing\), every native press has zero effect. The correct graph has one empty boundary word and **two parallel target-zero loops**, with press labels zero and one. There is no target-one arc. A zero target has all \(2^n\) selections; a nonzero target has none. The implementation retains the all-binary-words family symbolically and can enumerate it lazily. Treating this graph as one unlabeled loop would discard witnesses.

A nonempty integer-offset support can still act as zero for some small \(n\), because residues cancel. The general closed-threading theorem already covers that situation. No size-specific simplification or hidden leading-coefficient division is needed.

## 5. What the reader does in the geometry

The complete implementation is [read_model.py](read_model.py), with an independent browser implementation in [reader.js](reader.js). Neither loads the native source or its normalized support.

### 5.1 Reach a later target and retain every selection

For an initial state \(x\) and desired state \(y\), compute the required change \(t=x\oplus y\). At tile \(i\), retain arcs with target color \(t_{i+d}\).

For a nonzero law, start once at every boundary word. Each target color specifies one next arc, so each seed determines one complete threading. Keep exactly the seeds whose terminal boundary equals their initial boundary. The theorem proves that the retained paths are exactly all parity selections reaching the target, without duplication.

For an unreachable target, the complete obstruction consists of every seed's checked transition trace and unequal terminal boundary. All possible seeds have been exhausted, so there is no missing candidate. The browser allows inspection of both successful and failed seams.

### 5.2 Apply a later selection

Given \(u\), set the initial boundary to its preceding \(r\) periodically repeated bits. At step \(i\), take the unique arc with press label \(u_i\). Read its target color into native address \(i+d\bmod n\). This path closes and returns \(L_nu\). XOR that effect with any initial state to obtain the final state.

The same local relation supports both directions: a target query fixes target labels, while a forward query fixes press labels.

### 5.3 Compose actions and investigate alternatives

If two closed threadings denote \((u,t)\) and \((v,z)\), XOR corresponding port bits and arc labels. Equations (2) and (3) are linear, so the resulting threading is admitted and closed. It denotes

$$
(u\oplus v,\ t\oplus z).
$$

Thus geometric composition is native composition of command effects. The reader may then inspect all alternative selections with the same combined target, rather than being restricted to the initially composed word.

### 5.4 Shortest native word and all ordered histories

For a selection \(u\), a concrete native word lists each selected address once, in increasing order. Its length is the Hamming weight \(|u|\). Any ordered history inducing the same selection has counts

$$
\#_i=u_i+2k_i,\qquad k_i\in\mathbb Z_{\geq0}.
$$

Therefore its length is \(|u|+2\sum_i k_i\geq|u|\). Minimizing \(|u|\) across all accepted paths gives a globally shortest native macro word for the target.

The complete ordered-history family is also exact: choose any accepted \(u\), choose arbitrary nonnegative integers \(k_i\), and choose any ordering of the multiset with \(u_i+2k_i\) copies of address \(i\). Every generated word has the required effect. Conversely, every native history has one such parity vector and such counts, so every history is covered. This is an infinite family when a target is reachable and \(n\geq1\); it is not confused with the finite set of parity paths.

The command-line histories operation enumerates exactly all histories up to a requested finite length. Its exponential enumeration cost is explicit. There is no claim that an infinite family can be printed as a finite list.

## 6. A uniform parameter invariant obtained from the graph

For a nonzero law, let \(f_0\) map each boundary word to the destination of its target-zero arc. This map is linear. It is invertible: the next boundary gives the most recent \(r-1\) prior bits and the emitted bit, while the highest tap, equal to one, recovers the discarded oldest bit. For \(r=0\), it is the identity on the singleton empty boundary.

Thus the zero-color graph is a disjoint union of directed cycles. Let their lengths be \(c_1,\ldots,c_m\). The endpoint map for a chosen target is an affine map

$$
H_t(h)=f_0^n(h)\oplus b_t,
$$

because composing linear-plus-constant transitions preserves that form. Closure requires

$$
(I\oplus f_0^n)h=b_t.
\tag{4}
$$

If one seed \(h_*\) closes, every other closing seed is exactly \(h_*\oplus k\) with \(f_0^n(k)=k\). Consequently every reachable target has

$$
K(n)=\sum_{\{j:c_j\mid n\}}c_j
\tag{5}
$$

distinct selections. A vertex is fixed by the \(n\)-th power precisely when its cycle length divides \(n\), which proves (5). The native effect map is linear, so its equal-sized fibres partition the \(2^n\) selections. There are exactly \(2^n/K(n)\) reachable targets, a fraction \(1/K(n)\) of all targets.

This parameter law is established for all positive integers \(n\) by the finite graph and the theorem. Its periodicity divides \(\operatorname{lcm}(c_1,\ldots,c_m)\). One need not build native state tables at multiple sizes or infer a pattern from previews.

This is also an invariant visible during work: before selecting a target, the reader can determine from the cycle lengths whether every target will have a unique witness, or whether nontrivial restrictions and multiple witnesses are possible at the chosen size.

## 7. Independent construction and later use

### 7.1 Recorded order

The experiment used distinct agents in one shared environment. It establishes procedural separation of source authorship, construction, and subsequent questions; it does not establish cryptographic isolation or human usability.

| Stage | Recorded UTC time on 2026-12-05 | Evidence |
|---|---|---|
| Method, compiler, reader, checker, prepared comparator, and browser code frozen | 18:19:45 | [method-freeze.json](evidence/method-freeze.json) |
| Independent native program and changed program selected | After the method freeze | [source-choice.json](evidence/source-choice.json) |
| Second designer compiled and locally verified both graphs without \(n\) or targets; graph files frozen | 18:21:57 | [model-freeze.json](evidence/model-freeze.json) |
| Independent reader inspected graph data, then froze six questions | 18:24:52 | [reader-questions.json](evidence/reader-questions.json) |
| Graph-only readings, complete fibres, and prepared comparison recorded | After question freeze | [reader-results.json](evidence/reader-results.json.gz) |
| Native programs used to audit the returned histories and finite fibres | After graph readings | [holdout-audit.json](evidence/holdout-audit.json) |

The source author inspected native syntax and rough bounds but did not normalize the program, compute its memory or cycle geometry, choose \(n\), or calculate kernels, targets, or witnesses. The second designer used the previously frozen procedure. The future reader did not load the source programs or compilation receipts before choosing or answering the questions.

Generic interface smoke tests also ran after model publication using fixed development words. Their results were not supplied to the independent reader as question choices. The six reported questions and their complete answers remain separately frozen.

### 7.2 Fresh native law and meaningful change

The independent source is a staggered diagnostic pulse:

~~~haskell
primary =
  Seq
    [ Echo 3 (Seq [Flip (-1), Flip 1])
    , Shift 1 (Echo 2 (Flip 0))
    , Flip 6
    ]

changed =
  Seq
    [ Echo 3 (Seq [Flip (-1), Flip 1])
    , Shift 1 (Echo 2 (Flip 0))
    , Flip 7
    ]
~~~

These are native instructions, not supplied action coefficients. The source change moves the final marker one address later.

The compiler derives the following:

| Derived property | Primary law | Changed law |
|---|---|---|
| Syntax nodes | 9 | 9 |
| Literal primitive flips per native press | 7 | 7 |
| Charged normalization operations | 21 | 21 |
| Odd integer offsets \(S\) | \(\{-1,2,3,4,6\}\) | \(\{-1,2,3,4,7\}\) |
| Target alignment \(d\) | \(-1\) | \(-1\) |
| Normalized taps \(T\) | \(\{0,3,4,5,7\}\) | \(\{0,3,4,5,8\}\) |
| Memory \(r\) | 7 | 8 |
| Boundary words / labelled arcs | 128 / 256 | 256 / 512 |
| Zero-color cycles | One fixed vertex and one 127-cycle | One fixed vertex and fifteen 17-cycles |

[Compilation receipts](evidence/compile-holdout.json), [changed-law receipt](evidence/compile-holdout_changed.json), and [prepared graph certificates](evidence/reader-results.json.gz) reproduce every entry.

The two derived graphs have different numbers of vertices and different zero-color cycle structures. The change cannot be achieved by relabeling vertices of an unchanged graph.

![Derived zero-color graphs, a later closed threading, native readback, and the complete 256-selection weight distribution.](Q191-request-02-geometry.png)

Equations (4) and (5) give, for all \(n\geq1\),

$$
K_{\rm primary}(n)=
\begin{cases}
128&127\mid n,\\
1&127\nmid n,
\end{cases}
\qquad
K_{\rm changed}(n)=
\begin{cases}
256&17\mid n,\\
1&17\nmid n.
\end{cases}
$$

At the other lengths every target is reachable with exactly one selection. At exceptional lengths, each reachable target has the displayed multiplicity and only the reciprocal fraction of targets is reachable.

### 7.3 A later composition whose best witness was not supplied

After construction, the reader selected the changed law, \(n=17\), and the selections

~~~text
u = 10100100100101001
v = 01101000101000101
~~~

The graph's forward readings are

~~~text
L(u) = 11011101100111100
L(v) = 11111010001000101
~~~

Composing the threadings gives

~~~text
u XOR v       = 11001100001101100
L(u) XOR L(v) = 00100111101111001
~~~

The initially composed native word presses addresses

$$
[0,1,4,5,10,11,13,14].
$$

The reader then threaded every seed for that target. Every one of the 256 seams closes. The complete weight distribution is:

| Native macro commands | Number of selections |
|---:|---:|
| 2 | 1 |
| 4 | 7 |
| 6 | 53 |
| 8 | 90 |
| 10 | 79 |
| 12 | 23 |
| 14 | 3 |

The unique minimum-weight selection is

~~~text
selection = 00010000010000000
native word = [3, 9]
initial and terminal boundary = 10000000
~~~

This is an unfamiliar result chosen after construction: a composed eight-command witness can be replaced by a two-command word, while all 256 selections remain available for subsequent choices. A prepared particular-solution solver returns \([0,4,5,6]\) for its default seed, a valid four-command witness. Finding one witness, finding a shortest witness, and preserving all witnesses therefore give different answers in this experiment.

Native replay supplies an additional short check. At \(n=17\), press 3 changes \(\{2,5,6,7,10\}\), and press 9 changes \(\{8,11,12,13,16\}\). Their XOR is exactly the displayed ten-bit target. One macro changes five distinct bits at this length, so neither zero nor one command can produce that target. The full graph fibre additionally proves uniqueness of the two-command selection. Two macro commands execute fourteen literal primitive flips; their cancellations are not treated as free physical operations.

### 7.4 A located obstruction and a law-dependent reversal

Another frozen question chose

~~~text
initial = 11001010010010010
desired = 11001110010010010
change  = 00000100000000000
~~~

Only bit 5 changes. Under the primary law, the unique selection is

$$
[2,4,5,9,10,11,14].
$$

Under the changed law, every initial boundary \(q\) terminates at

$$
q\oplus\mathtt{11110010}.
$$

The displayed mask is an eight-bit word, not a decimal integer. It is the same nonzero word for all 256 seeds. Every seam therefore fails. The result is an explicit obstruction in the delivered geometry, with a complete transition trace for each seed.

At \(n=127\), a later one-bit target at index 63 reverses the comparison. The primary law has no selection: every boundary terminates at \(q\oplus\mathtt{1011010}\). The changed law has a unique selection, using 89 native commands. The full native word is retained in the reading summary.

The altered marker changes both the geometry and the warranted answer. A coarse invariant such as total parity cannot express these results: each fresh pulse has odd total support, and the obstructions depend on the derived seam dynamics.

### 7.5 Further choices retained by the same model

At \(n=5\), shorter than either memory:

- primary selection 10110 produces target 00100;
- target 10101 has unique primary word \([0,1,4]\);
- the same target has unique changed-law word \([1,2,4]\).

No size-dependent source simplification is performed by the reader.

At \(n=127\), the reader also chose two dense primary-law actions. Their combined target has 128 selections. The directly composed selection uses 61 commands; the unique minimum-weight selection uses 49:

~~~text
[1,5,6,7,9,10,11,13,18,24,25,27,28,29,30,33,35,36,37,40,
 41,44,45,48,51,59,64,65,66,67,70,75,80,83,87,89,91,92,94,
 96,97,98,100,101,105,112,113,115,116]
~~~

The exact chosen inputs, target, every alternative selection, and every path are preserved in the question and result files. All six frozen questions were answered; no selected question remains pending.

## 8. The disclosed path/cycle distinction

The attachment's example is a control, not evidence that the method discovered geometry for the fresh source.

For a path with vertices \(0,\ldots,n-1\), let \(u_i\) select edge \((i,i+1)\). Introduce boundary values \(u_{-1}=u_{n-1}=0\). The target equations are

$$
t_i=u_{i-1}\oplus u_i,\qquad 0\leq i<n.
$$

Use the same one-memory-bit tile as the pair-flip law, but fix both external ports to zero. The recurrence gives

$$
u_i=t_0\oplus\cdots\oplus t_i,\qquad 0\leq i<n-1.
$$

The last port closes exactly when total target parity is even. If it closes, the selection is unique. The padded final press bit is a boundary constraint, not an additional native path edge, and is excluded from readback. For \(n=1\), there are no native moves and only the zero target is reachable.

For a cycle of length \(n\geq3\), join the external ports without fixing their common bit. Total even parity permits both seeds. Their selections differ by the all-ones vector; total odd parity permits neither. Thus the same local tile, with the appropriate source-derived boundary condition, distinguishes the unique path witness from the two cycle selections.

[check_path_cycle.py](check_path_cycle.py) implements this control and independently replays endpoint flips. It exhausts all target words for paths of sizes 1 through 8 and cycles of sizes 3 through 8. The control does not replace the fresh-source experiment.

The parity invariant certifies existence after reading the target. Producing the selected edges still requires the prefix calculation and the output of their indices. An existence certificate does not erase witness production cost.

## 9. Costs and comparison with prepared symbolic work

Let \(L\) be source encoding length, \(B\) the maximum relevant integer bit length, \(C\) the charged normalization work, \(F\) the literal primitive-flip count per macro, \(s=|S|\), \(r\) its span, \(H=2^r\), and \(K\) the number of selections for a reachable target.

The counters measure named set, integer, or packed-bit operations. They are not CPU-instruction counts. Integer bit cost and hash-table behavior are additional implementation costs; no polynomial-time claim in the compact binary source length is inferred from those counters.

| Stage | Required work or data | What is not free |
|---|---|---|
| Recognize source | Parse \(L\); perform the recursive parity normalization and record \(C,B,F\). | Intermediate supports and integer arithmetic. Large binary offsets can imply enormous span. |
| Derive symbolic tile | Specify \(r\) memory ports, the shift relation, and the \(s\) taps. | The recognition step that establishes these parameters. |
| Materialize local graph | \(H\) vertices and \(2H\) arcs; direct construction performs \(O(Hs)\) named tap reads and parity updates, plus label encoding. | Exponential dependence on \(r\), even though no native size \(n\) was chosen. |
| Choose length and state change | Read \(n\) bits, or both \(n\)-bit initial and desired states. | An arbitrary target needs \(\Omega(n)\) input bits. |
| Full geometric inverse reading | \(nH\) stored-arc traversals for a nonzero law. | Failed seeds as well as accepted seeds. |
| Store the complete audit trace | \(O(nH)\) state/arc records. | The implementation returns full traces for inspection; a decision-only scan could stream them. |
| Emit all selections | \(Kn\) binary symbols, plus chosen native-index lists. | A compressed family is not an explicit listing. |
| Emit one \(k\)-command word | \(k\) address entries, requiring \(O(k\log(n+1))\) bits with explicit fixed-width address entries. | The \(k\) native macro applications. |
| Execute that word literally | \(kF\) primitive flips. | Interpreter control and modular-address arithmetic are additional; algebraic cancellation does not retroactively remove executed primitives. |
| Display a window | A bounded number of tiles and exact labels. | Viewing all of a long path requires more windows or more display space. |

A short expression with a binary-encoded far offset can have exponentially large \(r\). The prototype rejects spans above eight instead of disguising the graph expansion. A symbolic \(r\)-register tile is a less expensive alternative description, but following every possible seed still has \(2^r\) alternatives.

The \(O(Hs)\) count is not a bit-complexity bound for unbounded \(r\). Explicit boundary names and arc endpoints require \(\Theta(H(r+1))\) bits, and each stored trace identifier requires \(O(r+1)\) bits. Likewise, \(kF\) counts primitive register writes rather than all interpreter instructions: the fresh seven-flip macros visit thirteen AST nodes per native press. These distinctions are recorded separately in the [native audit](evidence/holdout-audit.json).

### 9.1 Direct reasoning on the original compact program

Executing a given \(k\)-letter history directly costs \(kF\) primitive flips. Native execution verifies that history, but by itself does not find an unknown history or certify that every history was considered.

Direct symbolic reasoning can perform exactly the same semantic normalization as the compiler, obtain (1), and use recurrence or polynomial methods. It need not expand native states. Recognizing the linear translation structure has the same charge regardless of whether its result is drawn.

There is no claim that a symbolic reasoner must start over at every target. Once the recurrence or graph is prepared, it can be reused.

### 9.2 Strong prepared comparator

Write the zero-color transition as an \(r\times r\) binary matrix \(A\). For a fixed \(n\), prepare \(A^n\), reduce \(I\oplus A^n\), and retain the row-operation matrix. A classical dense implementation has an upper bound \(O(r^3\log n+r^3)\) field operations for this preparation. Starting directly from the normalized source, \(A\) can be built from the taps without materializing the \(2^r\)-state graph.

For a later target, scan its colors once to get \(b_t\), apply the prepared row operations to (4), and recover an affine family of closing seeds. Using the stored graph gives \(n\) table traversals plus \(O(r^2)\) bit work to decide consistency and obtain one seed. Reading one witness takes another \(n\) graph steps. Reading every witness takes \(Kn\) graph steps and emits the corresponding output.

The supplied [prepared_seam.py](prepared_seam.py) implements this comparator from the delivered graph alone. It records graph extraction and verification separately from matrix-power and elimination preparation. Its graph-input interface makes the comparison reproducible on exactly the same model; a source-based implementation can omit that graph extraction cost.

A prepared affine seed family is a stronger compact answer than a single particular solution. Finding a minimum-weight native word still requires optimizing over its alternatives; the first particular solution need not minimize weight.

### 9.3 Measured operation counts for the frozen queries

These are exact graph-edge traversal counts, not timing comparisons. Matrix preparation, row operations, emitted symbols, and emitted native addresses have separate counters in [prepared-benchmark.json](evidence/prepared-benchmark.json).

| Query | Geometric traversal of all seeds | Prepared target scan | Prepared one-witness trace | Prepared all-witness traces |
|---|---:|---:|---:|---:|
| Primary, \(n=17\), one-bit change | 2,176 | 17 | 17 | 17 |
| Changed, \(n=17\), impossible one-bit change | 4,352 | 17 | 0 | 0 |
| Changed, \(n=17\), 256-witness composition | 4,352 | 17 | 17 | 4,352 |
| Primary, \(n=127\), 128-witness composition | 16,256 | 127 | 127 | 16,256 |
| Primary, \(n=127\), impossible one-bit target | 16,256 | 127 | 0 | 0 |
| Changed, \(n=127\), unique one-bit target | 32,512 | 127 | 127 | 127 |

For the 256-witness query, explicit emission writes 4,352 selection bits and 2,176 native press indices. For the 128-witness query, it writes 16,256 selection bits and 8,128 native press indices.

The prepared symbolic method uses fewer traversals for decision and single-witness tasks. The geometry's demonstrated benefit is a reusable local witness relation, inspection of all alternatives and failures, native composition, and a cycle-derived invariant valid for every size. No runtime or human-performance advantage is claimed.

### 9.4 Finite expansion

A full native state-transition graph has \(2^n\) states and \(n2^n\) directed arcs when every state and every indexed macro command is explicitly recorded. A table restricted to the orbit of zero has \(2^n/K(n)\) states. A dense linear action matrix instead has \(n^2\) bits, while a circulant or recurrence description retains the compact local law.

The local tile graph is independent of \(n\), but that alone does not make it superior to the strongest symbolic description, which is also compact. The comparison distinguishes native state expansion, local boundary expansion, and compact algebraic preparation.

## 10. Exact reading, finite windows, and physical limits

This domain is discrete. No approximate observation of an unknown real function is used. Every decision and native witness is exact.

The displayed coordinates are only a layout of exact port labels and declared incidences. For a nonzero law, the browser exposes one admitted tile, a moving window of at most nine successive tiles, all seed/terminal pairs, the complete selected trace, and every accepted selection. For the zero law it displays the exact all-binary-words family when reachable; the reader can inspect any chosen selection through the forward operation. A viewport does not delete omitted phases; the phase index and trace identify them exactly.

To investigate a different phase, the reader changes the window or step index. To investigate a target longer than the browser limit, the reader supplies the complete finite word to the command-line reader. To print every witness, the reader must provide storage and output time for \(Kn\) bits and the requested indices. To request all ordered histories, the reader must either retain the exact unbounded description or select a finite enumeration bound.

A raster with only \(B_{\rm display}\) bits of possible states cannot distinguish more than \(2^{B_{\rm display}}\) alternatives. It therefore cannot simultaneously and injectively display arbitrarily many distinct exact states. This follows by counting. Exact symbolic labels, successive views, and growing input/output resources are the justified alternative used here. Pixel equality is never an equality test.

The prototype does not establish a human-usability result. Its browser arithmetic and DOM actions are tested in Node with a complete minimal DOM for the used methods; that is not a full browser-layout test. The separately generated static figure is inspected as an image. The mathematical warrant rests on the exact graph, certificate, and proof, not on perceptual discrimination of pixels.

## 11. Why there is no unrestricted effective promise

Suppose a terminating algorithm took every finite mathematical presentation, produced a geometric model, and supplied a terminating exact reader for every later native word-equality question. Apply it to arbitrary finite group presentations. Construction followed by reading equality with the identity would decide their word problems.

There are finitely presented groups with an undecidable word problem. Boone's primary statement is Result a in [The Word Problem, 1958](https://aemea.org/math/Word_Problem.pdf). Thus the proposed universal constructor-plus-total-reader cannot exist. This contradiction concerns effective complete reading; it does not forbid abstract geometric spaces or procedures that sometimes fail to conclude.

The positive additional premise here is a syntactically verified, state-independent, finite-support XOR action with a finite boundary interface. That premise supports a complete construction and total finite-word reader. An arbitrary state-dependent program is rejected by the grammar; a materialization exceeding the declared budget receives a resource failure. These are located conflicts in the computational and representation promises, not unresolved reachability answers within the admitted domain.

For a larger finite span outside the prototype's materialization domain, the derived register tile is still an exact mathematical alternative to full local materialization. The current executable deliberately promises the fully inspectable graph only through span eight. Enlarging that bound requires paying for the additional boundary alternatives or implementing a symbolic reader with its own explicit resource contract.

## 12. Reviewer procedure, verification, and issue closure

### 12.1 Ask an unannounced question

Open [Q191-request-02-models.html](Q191-request-02-models.html). Select either delivered law. Enter any binary desired state and optional initial state; the word length chooses \(n\). Select a successful or failed boundary seed, step through its tiles, and inspect the native word and final seam. Enter arbitrary selections to apply or compose them.

From the extracted bundle directory, the following commands require only Python 3.10 or later:

~~~bash
python3 read_model.py models/holdout_changed.json reach 00100111101111001 --summary
python3 read_model.py models/holdout_changed.json trace 00100111101111001 128
python3 read_model.py models/holdout_changed.json forward 00010000010000000
python3 read_model.py models/holdout_changed.json compose 10100100100101001 01101000101000101
python3 read_model.py models/holdout_changed.json all 00100111101111001
python3 read_model.py models/holdout_changed.json histories 00100111101111001 --max-length 2
~~~

The histories command returns both ordered two-command witnesses, \([3,9]\) and \([9,3]\). The all command emits the 256 parity selections. The full reach command, without the summary option, returns every seed trace, including failed seams where present. Replace the supplied binary words with a later question; no recompilation of the source is needed.

A new source in the frozen grammar can be compiled and checked:

~~~bash
python3 compile_model.py sources/holdout.json -o replay-model.json --receipt replay-compile.json
python3 verify_native.py sources/holdout.json replay-model.json --compilation replay-compile.json --finite-max 8 --output replay-audit.json
python3 build_viewer.py replay-model.json -o replay-model.html
~~~

### 12.2 Reproduce the evidence

~~~bash
python3 test_verifier.py
python3 audit_prepared.py
python3 test_reader.py
python3 check_path_cycle.py
python3 audit_holdout.py
python3 independent_read.py models/holdout.json models/holdout_changed.json evidence/reader-questions.json -o reader-results-reproduced.json
~~~

The JavaScript interface check invoked by `test_reader.py` additionally requires Node.js. The native and prepared Python checks use the standard library.

The independent native verifier imports neither compiler nor reader. It checks the original AST's literal flip multiplicities against every local arc, recursively executes native programs for finite register audits, traces every target-colored seed independently, checks full selection fibres and shortest words, and verifies the supplied forward and composition results.

Development checks cover 3,570 complete native selections and 3,570 complete target fibres across seven disclosed controls, including a width-eight rule and all \(n=1,\ldots,8\); 63 deliberate corruptions are rejected. The prepared comparator's separate development audit covers 192 preparations, 4,032 exhaustive target queries, and zero-law cases through length ten. The JavaScript checks cover exact large alignments, complete fibres, short cycles, zero laws, forward application, composition, and interface actions. Exact receipts state the executed counts.

After the independent questions and graph readings were frozen, [audit_holdout.py](audit_holdout.py) checked all six questions and eight complete later fibres, including 1,536 seams and 77,824 traced edges. It recursively replayed all 388 geometric native witness words and all 388 prepared witness words. It also checked every selection and target for both fresh sources at \(n=1,\ldots,8\): 1,020 native selections and 1,020 complete target fibres. These checks include registers shorter than the derived memory. The audit performed 24,796 native macro executions, totaling 173,572 literal primitive flips, and verified that every frozen method, source, model, and question hash remained unchanged. [holdout-audit.json](evidence/holdout-audit.json) records the counts and links the per-model receipts. At \(n=5\), direct execution of all seven primitive flips gives effects `01110` and `00010` for the two laws; the receipts retain the repeated modular addresses and their cancellations.

These checks detect implementation mistakes. The recognition induction, closed-threading bijection, degenerate-case treatment, and cycle-count theorem supply the unbounded mathematical guarantee.

### 12.3 Requirement-to-resolution map

| Request | Resolution |
|---|---|
| Start with independently meaningful compact laws | Native pulse grammar and exact command semantics, §2. |
| Withhold expanded native relation, sufficient witness coordinates, and conventional subject renderer | Source files supply only programs; the adapter derives the action and memory, §§3–4. |
| Tell the next designer how recognition is performed and charge it | Structural parity normalization, resource rejection, and compilation receipts, §§2–3 and 9. |
| Derive what the geometry denotes and how to investigate it | Entire joint action/effect relation; forward, inverse, composition, minimum, and history acts, §§4–5. |
| Preserve the relevant native witnesses | Bijection on all selections plus exact lift to all ordered histories, §§4–5. |
| Support questions chosen after delivery | Parameter-free frozen graphs followed by six independently selected questions, §7. |
| Establish the claimed unbounded range | Proof for every positive \(n\), including short-register aliasing, plus exact cycle-based parameter laws, §§4 and 6. |
| Make a consequential law-to-geometry choice | Derived zero/singleton/general cases, necessary history distinctions, changed memory and cycle incidence, §§3–4 and 7. |
| Test a meaningful change to the laws | A one-address marker change alters memory, witness counts, and reachability, §7. |
| Distinguish invariant, one witness, and all witnesses | Path/cycle control and the 8-command/4-command/2-command fresh-source comparison, §§7–8. |
| Supply a working model and an unannounced reviewer procedure | Standalone interactive reader, complete command-line tools, and exact traces, §12. |
| Compare direct, strongest prepared, and expanded approaches | Recurrence/seam preparation, executable comparator, native tables and matrices, §9. |
| Charge construction, display, repeat use, and native readback | Stage-specific accounting, exact counters, macro/primitive distinction, §§9–10. |
| Justify approximation or additional resources where relevant | Exact symbolic semantics; explicit viewport, materialization, input, and output bounds, §10. |
| Locate a negative conflict and provide a working alternative | Undecidability of the unrestricted effective promise; completed finite-interface construction, §11. |

Within the declared domain, the requested construction, independent application, later questions, law-change test, witness guarantees, parameter proof, comparisons, and reviewer procedure are complete.
