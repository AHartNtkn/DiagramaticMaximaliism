# Unbounded later questions about one retained native trajectory

This is a mathematical and executable example of the general reduction. It is not a blind handoff or a human-performance trial. The native source and question family are stated first; no matrix, automaton, coordinates or useful spatial interpretation is an input to that source.

## 1. Original native commission

The source supplies one actual bit `a` at the beginning of a session. The native subject is the infinite sequence `x : N -> {0,1}` satisfying

`x(0)=a`, `x(0) XOR x(1)=1`,

`x(n+2)=x(n) XOR x(n+1)` for every natural number `n`.

The recipient will later ask any finite number of questions `(n,j)`, with `n>=0` and `j` either zero or one, asking for `x(n+j)` **of that same sequence**. A question's `n` is supplied by a finite stream of `n` pulse bits, followed by a zero terminator. The native input framing is: a one-bit query-begin event, those pulses and terminator, and the selector bit `j`. A zero query-begin event ends the session. This supplies an unbounded native parameter by elementary finite observations, without an unpriced integer parser. If an application instead starts from decimal notation, its conversion to this framing is an additional native computation.

The source bit can be read once. Query bits arrive later on a separate port. No source law changes during the session. The reader can retain bits, perform literal Boolean cases, and follow the fixed worksheet instructions. Resource claims are conditional on the actual source/communication, teaching, surface and work costs; the bounds below are supplied before any future query is selected. No fixed upper bound on `n` is imposed.

The original promise is not merely to return a value attained by some lawful sequence on each question. The initial source evidence and initial equation select one sequence, and every answer must refer to it. The general reduction therefore generates one source-dependent witness obligation followed by a universal later-query obligation.

## 2. Native proof and procedure

The equation `a XOR x(1)=1` forces `x(1)=1-a`. Primitive recursion gives existence of a sequence with initial pair `(a,1-a)` and the displayed recurrence. If two sequences have this initial pair and obey the recurrence, induction gives equality at every position. Thus the pair `(a,1-a)` uniquely denotes the intended infinite native witness. Storing this pair does not store an infinitely long list; it stores a finite name whose denotation is fixed by this existence-and-uniqueness proof.

Retain `a` and `1-a` in tape cells zero and one. At the beginning of each question, copy them, bit by bit, to work cells two and three. The invariant after `r` query pulses is

`(cell2,cell3) = (x(r),x(r+1))`.

It holds at zero pulses by the retained initial pair. Given the invariant and one additional pulse, replace `(u,v)` by `(v,u XOR v)`. The native recurrence proves the invariant for `r+1`. On the terminating zero, exactly `n` pulses have been processed; return work cell two for `j=0` or work cell three for `j=1`. Return the tape head to cell zero before accepting another question.

The extracted procedure updates work bits using only two nested binary case distinctions and literal bit writes. There is no integer register and no XOR oracle: the four Boolean cases are explicitly compiled to their literal results. It reads the source once, never updates the two retained bits after initialization, and never selects a new initial pair to repair an unfavorable later answer. This proves the same-witness promise for every finite later session, including queries asked in arbitrary order or repeated.

Termination of each answer follows from the promised finite pulse stream. An absent terminator or absent future question is missing input; it is not a native counterexample and does not authorize a guessed zero. The interpreter reports `blocked_input` on exhausted input. The protocol also has a genuine uniform space bound: four binary tape cells suffice for every `n`. The control state and fixed instruction card are additional explicitly displayed information, not uncharged data registers.

## 3. Exact scalar costs

The compiler's scalar instruction model charges one transition for each literal write, one-position head move, tape-bit test, one-bit port test, one-bit output or halt. External source/communication costs are added separately. The following accounting holds on every Boolean branch:

| Native phase | Scalar transitions |
|---|---:|
| Receive source bit, write initial pair, return head | 5 |
| Receive query-begin one | 1 |
| Copy cell zero to cell two and restore head | 6 |
| Move to cell one, copy it to cell three, return to zero | 8 |
| Move to first work cell | 2 |
| Process `n` pulse bits and their terminating zero | `7n+1` |
| Read selector and emit corresponding work bit | `2+2j` |
| Return head to cell zero | 2 |
| Receive final query-begin zero and halt | 2 |

One recurrence update uses six transitions: test `u`; move right; test `v`; write `u XOR v`; move left; write `v`. Each pulse adds its one-bit input test, so its cost is seven. The final failed pulse test contributes one.

For a completed session with questions `(n_i,j_i)`, the exact scalar transition count is therefore

`t = 7 + sum_i (22 + 7*n_i + 2*j_i)`.

The actual external bit transfers are one source bit, `1 + sum_i(n_i+3)` query bits, and one output bit per question. No source values, future query bits, whole-tuple outputs or final status words are hidden in the scalar count. The interpreter's audit log and final Python/JSON serialization are host verification work, not additional native outputs promised by this bit service. If a commissioned reader requires a printed log or a serialized final tape, that requires an additional explicit output procedure and cost.

The exact graphical construction has 62 states. With the delivered instruction/native legend its rectangle is 207 by 215 microcells, or 44,505 cells. At the renderer's nominal 18-pixel pitch it is 3,726 by 3,870 pixels; this is an artifact size, not a human legibility measurement. Every one of the 70 possible successor routes has been replayed through its printed slot and arrows. Its maximum route-only charge is 904 literal inspections and adjacent moves.

With glyph primitive bound `c`, native teaching cost `tau`, and actual external effect costs `E`, a sufficient full execution bound is

`tau + 32*c*44505*(t+1) + E`,

plus any required input normalization/native output readback not already supplied by the agreed pulse/bit interface. The native input and output meanings are explicit in §1; no decimal-to-unary operation is hidden. Actual proof invention, proof checking, native code elaboration, compilation, ruling/printing, source preparation and lesson preparation form the preparation coordinate. Those costs are not inferred from the small number of source observations.

This large bound is sufficient. It proves neither a human performance rate nor optimality. The same native proof and four bits can be used by a symbolic reader under the same source permissions, with the same scalar transition count and its own independently priced location/instruction implementation. The graphical construction adds its explicitly measured formal-model routing obligations. An exact tie can favor the simpler medium.

## 4. What the executable checks establish

Run:

```bash
python native_bit_compiler.py check
```

The read-only audit recomputes 266 sessions and 434 later replies for both source bits. It includes single questions for every `0<=n<=64`, reversed multiquestion sequences, repeats and a session reaching `n=1000`. It compares every answer with the native recurrence, checks that the retained cells have the same values at every output, verifies the exact formula above on every session, and checks that exactly one source bit was consumed.

It separately checks unavailable initial information, unavailable later information and an attempted move beyond allocated tape. The renderer is checked on every controller successor and on a controller whose two branches have the same successor. A printed-instruction replay follows the actual geometric gate/rail glyphs and all routing arrows for a later-question session, and agrees with the scalar controller on outputs, event consumption, final tape and transition count. A separate case uses native port names containing `T`, `R`, `*`, `B`, `0`, `1` and colons to check that literal names cannot be mistaken for route delimiters or instruction categories.

These finite checks test the implementation. The induction invariant proves correctness for unbounded `n`; finite replay does not prove it by sampling. The general proof derives the graphical reading and its bound; the maximum observed replay count is not substituted for the universal bound. The printed replay's glyph work is a stipulated machine-model count, not observed human work.

The provided example trace receives source bit one and later questions `(7,0),(2,1),(0,0),(12,1)`. It returns `0,1,1,0` in 246 scalar transitions. Those questions were selected by this example's author; they are not held-out evidence.

## 5. Changed law and a precise stopping boundary

Suppose the source law is changed between sessions from XOR to inclusive OR:

`x(n+2)=x(n) OR x(n+1)`,

while the initial source bit is zero and the initial pair remains `(0,1)`. Under the delivered XOR law the prefix is `(0,1,1,0)`, so `x(3)=0`. Under the changed OR law the prefix is `(0,1,1,1)`, so `x(3)=1`. Therefore the delivered old procedure has the wrong answer for the changed-law commission.

The old figure does not have a version input channel and does not claim to detect that law change automatically. Its native legend identifies the fixed XOR law. A source change is different from a legal later query under that law. On being told that the law has changed, stop applying the old native certificate; derive the new invariant/update, elaborate its four Boolean cases, and pass the revised native program through the **same** compiler and graphical reading. No new graphical interpretation is required. If the application instead needs automatic law/version-change detection, obtaining and checking an authentic version message is an additional native source operation that must be included in its program and budget.

Likewise, observing a different initial source bit for a new session requires new initialization and selection of that session's trajectory. A later query in an existing session does not authorize that replacement. A request for a value of the currently changing source rather than the retained trajectory is a different native use; its actual observation timing must be specified.

The commissioned fixed-law bit service stops successfully when its native proof, fixed-space obligation and composed resource vector fit the independently supplied reader/device contract. It reopens on a law change, a changed actuality/identity promise, a changed input encoding or a new resource condition. Merely asking another legal finite `(n,j)` does not reopen the proof or require another rendering.

## 6. Recorded assistance and repairs

The root supplied the original broad task and later required an actual compiler and unbounded retained-witness example. The sibling auditor accepted the native obligation/ghost-variable discipline and identified three required repairs: exact graphical coordinates, a uniform prequery memory bound, and an effective-policy rather than finite-trace converse. Root and auditor independently identified the first route reader's unpriced coordinate tests. The final renderer uses shaped start-slot and rail delimiters and a literal glyph scan, with the scan costs charged. The author additionally found and repaired text-label overlap, duplicate textual marker interpretation, and a collision between a native port named `T` and a tape test; `?P=name` and `?T` now have distinct printed syntax.

No prior sealed handoff, source key, historical reader result or earlier artifact was modified. These are later collaborative AI mathematical and implementation results, not independent human evidence.
