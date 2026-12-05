# Frozen method: native pulses to a reusable witness geometry

Version 1. This contract is fixed before the independent source is selected.

## Source and domain

A source is a JSON record with `name`, `family: "cyclic-register-pulse-v1"`,
and `pulse`. It denotes one native command `press(i)` on a binary register
indexed by `Z/nZ`, for every integer `n >= 1`. The command executes its finite
program at origin `i`. Primitive flips use indices modulo `n`. All other state
bits are unchanged. A source supplies no drawing, action matrix, transition
table, coordinates for witnesses, target, or value of `n`.

The complete program grammar is:

```haskell
data Pulse = Flip Integer
           | Seq [Pulse]
           | Shift Integer Pulse
           | Echo Integer Pulse

execute (Flip k)       i x = flipBit ((i+k) mod n) x
execute (Seq ps)       i x = foldl (\z p -> execute p i z) x ps
execute (Shift k p)    i x = execute p (i+k) x
execute (Echo k p)     i x = execute p (i+k) (execute p i x)
```

JSON encodings respectively use `{"op":"flip","offset":k}`,
`{"op":"seq","args":[...]}`, `{"op":"shift","by":k,"arg":p}`,
and `{"op":"echo","by":k,"arg":p}`. `Seq []` is the empty command.
The only optional source field is the descriptive string `description`.
No conditional or state-dependent program is admitted. Applicability is checked
by parsing this grammar, not by guessing what arbitrary executable code means.

The implemented resource domain admits at most 4096 AST nodes, depth 64, integer
literals of at most 256 bits, at most 4096 nonzero offsets after each AST node,
and at most 1,000,000 charged normalization operations. After normalization the
offset span must be at most 8. Violating a limit produces an explicit resource
failure, not an answer about reachability. These fixed limits are part of the
delivered prototype's domain; the mathematical construction is valid at every
finite span. There is no mathematical bound on `n` or on later finite words.

## Recognition and derivation

Normalize a pulse to the finite set S of offsets flipped an odd number of times.
`Flip k` yields {k}; `Seq` takes symmetric differences; `Shift k` adds k to each
offset; `Echo k` takes the symmetric difference of S and its translate by k.
Record AST size, expanded primitive-flip count, intermediate support sizes,
integer bit lengths, and normalization work. This is a source adapter whose
correctness follows by induction over the grammar. It never evaluates a native
state, chooses `n`, constructs an n-by-n action matrix, or enumerates 2^n states.

For nonempty S, set d=min S, T={k-d | k in S}, r=max T. At scan position i,
record the preceding r press bits (u[i-r],...,u[i-1]) at the left tile ports.
For each choice b=u[i], the right ports discard the oldest bit and append b.
The tile's output-color socket is

    a = b XOR XOR {u[i-j] : j in T, j>0}.

It denotes the original target bit t[(i+d) mod n]. Thus the compiler derives
both the amount of boundary memory and the admitted port fillings from S.
No graph family specialized to this source is supplied by its author.

Materialize the graph of port fillings: a vertex is an r-bit boundary word;
an arc has exact source/destination vertex IDs and labels `target=a`, `press=b`.
There are 2^r vertices and 2^(r+1) arcs. A tile strip is the graph repeated in
successive layers. After n layers identify corresponding first and final
boundary ports. Keep the initial phase; do not quotient cycles by rotation.
For S empty, use one vertex and two parallel arcs of target color 0, emitting
press bits 0 and 1. No arc has target color 1. For r=0 and S nonempty, one arc
per target color emits that same press bit.

The exact target alignment is a decimal string `target_shift`, so browser
integer parsing cannot round a large offset. The graph is the delivered model.
The source adapter and normalized support
are absent from the reader's inputs. The separate compilation receipt retains
the derivation so a reviewer can verify it against the original program.

## Native promises and geometric acts

After delivery the reader may choose any n>=1, initial state x and desired state
y (length-n binary words). Filter tile i by a=(x XOR y)[(i+d) mod n], then follow
its admitted arcs. Retain exactly paths whose final memory equals initial memory.
Reading the press labels gives all parity selections u with press(u)(x)=y.
For nonempty S, each initial memory gives exactly one path under the chosen
target colors, so enumerating every seed and recording each seam suffices.
The zero law has all 2^n selections for x=y and none otherwise; retain its
branching graph and describe the free choices symbolically unless enumerating.

The reader can inspect any path step, choose a seed, change targets, find a
minimum-length native word among the retained parity selections, forward-read
a chosen selection, and XOR two selections to compose their native actions.
All these acts use the fixed arcs and exact port labels. No elimination, gcd,
normal-form computation, or native source execution occurs in the reader.

All parity selections are promised, not merely one solution or an invariant.
All finite ordered native histories are also specified without conflating them
with selections: choose an accepted u, choose integers k_i>=0, and permute the
multiset with u_i+2*k_i copies of press(i). This generates exactly every ordered
history reaching the target. The default emitted word uses each selected
index once, in increasing order. Finding a shortest such word means minimizing
Hamming weight over accepted paths. Repeated presses cannot shorten it.

## Coverage, resource, and proof obligations

For every n, periodic extension of u supplies a unique closed path. Conversely,
periodically repeating a closed path forces its state bits to equal the stated
preceding press bits. These maps are inverse, including n<=r and offset aliasing.
Each local constraint is exactly the normalized native law. Native execution is
therefore equivalent to closed path existence, with a bijection on selections.

The model is constructed without n or a query. Display windows do not remove
the rest of the exact graph/trace. Exact integer labels govern equality and
gluing; geometric proximity and line crossings are not incidence. The HTML
reader limits target length to 2048 for responsiveness and displays at most
32 columns at once. The command-line reader has no such mathematical limit;
memory, input/output length, and available machine time still bound a run.

Separate costs: source recognition and its intermediate expansion; 2^r graph
vertices and 2^(r+1) arcs; O(n*2^r) table steps per full nonzero-law reading;
O(n) trace for one chosen path; output size for all accepted paths; and k native
steps for a k-letter emitted word. A native step is a complete `press(i)` macro;
literal primitive execution additionally costs k times the recorded number of
expanded primitive flips per macro. A prepared seam linear solver can be faster;
the claim is a reusable locally checkable witness geometry, not a speedup.

## Independent experiment order

1. Freeze this contract, compiler, source-free reader, and independent checker.
2. A separate source author chooses a compact pulse and a substantive changed
   law, without choosing n, targets, witnesses, kernels, or coordinates.
3. A second designer applies the frozen compiler to these sources; verify and
   freeze the resulting graphs before any selected question is known.
4. A separate reader selects n, target(s), and compositions, uses graph data
   only, and records complete path/seam evidence and decoded native words.
5. Replay the words independently against the compact pulse semantics and
   check the complete fibres at finite test sizes. The all-n guarantee comes
   from the proof, not these tests.

The record is an independent agent experiment in one shared environment. It is
not a human usability study or a cryptographically isolated blind trial.
