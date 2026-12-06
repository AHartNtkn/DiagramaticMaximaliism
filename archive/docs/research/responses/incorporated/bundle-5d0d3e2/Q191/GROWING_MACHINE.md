# Growing local-rule fallback and exact bounded extraction

`growing_machine.py` supplies the constructive alternative to the
finite-state discovery obstruction and a general variable-input local
execution API. It compiles a finite deterministic
machine transition table into displayed rows, control nodes, tape marks,
and a six-act Tick protocol. The native source specifies total rules for
every nonhalting control state and tape symbol. Halting states receive
explicit absorbing display rows.

The compiled reader receives only this apparatus and a finite tick input.
At each tick it reads the head-marked symbol, selects the matching
displayed row, writes one symbol, moves the head by at most one cell,
moves the control token, and reads the new node's halt label. The trace
records these acts and every visible tape snapshot. It neither receives
the native machine nor calls a native evaluator. A separate audit
performs native replay after these results are produced.

Starting from a blank tape, after $n$ ticks at most $n+1$ tape cells have
been visited. Keeping only the current configuration uses this many
cells plus the head/control marks. Keeping every complete snapshot uses
at most $(n+1)(n+2)/2$ tape-cell records. The example reader deliberately
keeps snapshots to expose every decisive transition. It also reports
linear-scan table comparisons. Exact address and integer bit costs are
additional. Paging would change visibility, not eliminate stored state.

The result answers whether the native machine halted within the finite
number of delivered ticks. A zero result makes no claim about all later
ticks. This is literal computation through disclosed local rules, with
no claimed structural compression.

## Uniform variable-input execution

`read_until_halt` accepts the same fixed compiled apparatus plus an
explicit finite initial tape, integer head address, and initial control
node. All unlisted tape addresses have the declared blank symbol. It
uses the displayed local rows to select every branch and transition,
continues until a halt label is reached, and returns the exact final
finite tape, head, control, and complete transition trace. It receives
neither the native source nor a decoder callback.

An effective caller supplies native input encoding and native output
decoding. The returned finite configuration is the decoder's input;
input encoding and readback are distinct charged operations. This API
does not recognize arbitrary program semantics or adapt an arbitrary
axiom presentation. A uniform native algorithm and its effective
encoding/decoding must already be supplied or established by a semantic
bridge.

With no execution cap, termination requires a true termination premise
for the supplied program on the promised inputs. The implementation
does not decide that premise. An optional `max_ticks` cap returns
`UNFINISHED_RESOURCE_CAP` if no halt has been reached. That status
asserts only the recorded finite prefix, and licenses neither an answer
from an unfinished tape nor a nontermination conclusion.

If the initially displayed interval has $I$ cells, after $n$ transitions
the displayed interval has at most $I+n$ cells. Saving all snapshots
uses at most $(n+1)I+n(n+1)/2$ cell records. Sparse input addresses can
have a large intervening span; the implementation charges this displayed
span separately from the number of supplied input marks. A transition
cap does not erase injection, output readback, address-bit, or snapshot
costs.

### A complete total fixture on later native inputs

One fixed two-state machine increments a nonnegative integer supplied
later as a finite little-endian binary word at addresses $0,\ldots,k-1$.
Its head starts at zero in state `carry`. Its three nonhalting rows are:

| Read mark | Write mark | Head motion | Next control |
|---|---|---:|---|
| `0` | `1` | 0 | `halt` |
| `1` | `0` | +1 | `carry` |
| blank `_` | `1` | 0 | `halt` |

The input encoder uses repeated integer division by two. Zero is encoded
as the one-digit word `0`. The output decoder reads the finite binary
digits and sums their exact powers of two; it does not call the native
increment operation. Both functions are complete executable code.

For correctness, let $r$ be the number of initial consecutive low-order
ones. The machine replaces those $r$ ones by zeros and replaces the
following zero or blank by one. Its numerical change is
$2^r-(2^r-1)=1$; all higher digits remain unchanged. A finite $k$-digit
input has a first zero or a following blank within $k+1$ transitions,
so the same fixed program terminates on every promised native input.
This is a uniform total algorithm, not a separately chosen program for
each input.

The audit uses 13 inputs including zero, ordinary noncarry increments,
several carry chains, and $2^{130}-1$. It checks input encoding against
native integer values, every resulting configuration against an
independent native transition interpreter, and final decoded output
against native integer addition. Separate caps exercise an unfinished
carry and a nonhalting toggle. The exact counts are recorded under
`variable_input_until_halt` in the audit, separately from the original
blank-tape horizon and finite-graph checks.

## A finite native configuration bound

Suppose execution is confined to an interval of $s$ tape positions, with
$q$ control states and $a$ symbols. Then there are at most

$$C=q\,s\,a^s$$

possible complete configurations. Simulate until a halt or repeated
complete configuration. A first halt at time $h$ licenses the finite
Moore chain with $h$ zero-labelled states followed by one absorbing
one-labelled state. A repeated nonhalting configuration licenses the
single zero-labelled self-loop, by determinism.

`extract_with_bound` implements this procedure and records every
configuration and selected displayed row. Its independent checker
checks the initialization, each local transition, the first halt or
repeated configuration, and the resulting finite graph. If the execution
leaves the proposed interval, the result is `UNKNOWN_BOUND_ESCAPE` and
has no finite graph. The program never changes a native boundary-crossing
transition to force the proposed bound to hold. Thus a verified native
confinement premise makes the procedure complete; without that premise,
an escaping execution is an explicit failure of the proposed bound.

All retained memory counts in this resource argument. A finite drawing
with an unbounded integer counter has infinitely many possible states
and is outside the finite-state discovery theorem. The externally
delivered Tick stream is input, not hidden remembered phase.

## Reproducible fixtures

The complete audit uses three separately specified native tables:

| Native law | Growing reader | Bound result |
|---|---|---|
| Write, return, finish | First halt at tick 3 | Four-state exact threshold graph |
| Toggle one tape cell forever | Output zero after every finite run | Checked two-configuration cycle; one-state exact graph |
| Move right forever | Add one visible blank cell per tick | Proposed two-cell bound escapes; result UNKNOWN |

The implementation compares growing runs at every horizon from zero
through twelve with native execution, including the complete control,
head, and nonblank tape: 39 comparisons. It separately compares the two
conclusive finite graphs at every horizon from zero through 32: 66
comparisons. The local transition and repetition certificates justify the
claims beyond these finite checks. Incorrect transition evidence and
an incorrect finite-graph output are both rejected.

From the directory containing this note:

```sh
python growing_machine.py audit --output-dir evidence
python growing_machine.py read evidence/machine-halts_after_3-apparatus.json --ticks 5
python growing_machine.py check-bound evidence/machine-nonhalting_toggle-apparatus.json evidence/machine-nonhalting_toggle-bound.json
python growing_machine.py bound evidence/machine-unbounded_walk-apparatus.json --left 0 --right 1
python growing_machine.py until-halt evidence/machine-binary-increment-apparatus.json evidence/machine-binary-increment-input15.json
python growing_machine.py until-halt evidence/machine-binary-increment-apparatus.json evidence/machine-binary-increment-input15.json --max-ticks 2
```

The audit writes all three native sources, compiled apparatuses, and
bound certificates, plus `evidence/growing-machine-audit.json` and
`evidence/machine-visible-trace.svg`. The SVG displays the actual local
rule rows and tape marks for the three-step halting fixture.

The variable-input extension additionally saves the single binary
increment source/apparatus, a later input configuration for 15, and its
full carry trace/readback. The original blank-tape API and original
source, apparatus, and bound-certificate formats are unchanged.
