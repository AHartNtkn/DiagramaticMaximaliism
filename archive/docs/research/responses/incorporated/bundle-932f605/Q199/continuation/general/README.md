# Native proof to a fixed spatial worksheet

This is the public entry point for the general Q199 reduction and its executable back end. Start with the original source and mathematical use. Do not start by selecting a display grammar or a successful visual interpretation.

## Work from the original brief

1. Record the native source semantics, actual observations/actions and their timing, initial reader knowledge, promised uses, required witness/version identities, and independent budgets.
2. Translate the promised outcomes literally into native clauses. Preserve the original native question interface by default. An auxiliary invariant or smaller query language needs a proved native translation covering every original question. Separate actuality, possibility, certainty and selection. If two native readings remain, ask about an outcome on which they disagree, before proposing a picture.
3. At actual history `h`, require each unqualified answer to work on every native source execution compatible with the evidence. Do not condition that set on the answer itself. Actual-source and witness promises retain their existence premises; inconsistent evidence is not a license to assert any actual answer.
4. Prove a causal native procedure under those obligations. Hidden source values can occur in the proof but cannot be computational inputs. Every computed case split, arithmetic operation, witness choice and source effect needs a realized implementation. A constructive native proof is permitted application mathematics; no graphical construction need appear in it.
5. Elaborate its computation to the complete bit interface below. Charge all scans, bit copies, source/input/output transfers, proof/compilation work and native name normalization. Prove its native correctness, its time bound, and a space bound uniform over the later questions promised for one fixed sheet.
6. Compile and render. The graphical readings and location costs are fixed below. Compare the complete vector with the original budget. A larger sufficient bound is not a lower bound on other algorithms.
7. Stop when all original uses and required joint identities are covered, the total bound fits, and any separately claimed human-learning/performance condition has its evidence. A new source law, use or identity requirement reopens its affected native obligation.

The general proof, including the upstream necessity argument and unrestricted finite-preference-elicitation limit, is `native-obligations-and-extraction.md`. The concrete native derivation and complete bound for an unbounded family are in `recurrence-native-proof.md`.

## Exact computational interface

The one tape is a fixed explicit list of literal binary cells. It has one head. These are its only native instructions:

| Instruction | Meaning |
|---|---|
| `write` | Replace the current tape bit by the stated bit |
| `move` | Move the head one tape position left or right; crossing the allocated boundary is a fault |
| tape test | Read the current bit and branch |
| input test | Receive exactly one bit from the named lawful native port and branch |
| `emit` | Emit one literal/current bit on the named port |
| `halt` | End the session |

Sequencing, conditionals and while loops are compiled to these scalar instructions. There is no whole-integer operation, array addressing operation, source-truth query, free equality test on unbounded names, or invisible extra work tape. Port access permissions and the meaning of their bit strings come from the original native source contract. The generic interpreter supplies no proof that arbitrary port interactions are authorized.

Native data serialization is work, not a hidden front end. If the original question is a decimal integer and the procedure expects a unary bit stream, provide and charge the conversion. A native input already supplied as a pulse stream requires no such conversion. Similarly, a returned finite code is sufficient only when its native readback was agreed or taught at a stated cost.

## Program JSON

A complete program record has exactly these five fields:

```json
{
  "format": "native-bit-program-v1",
  "tape": [0],
  "head": 0,
  "program": {
    "op": "if",
    "test": {"kind": "input", "port": "source"},
    "zero": {"op": "emit", "port": "answer", "value": 0},
    "one": {"op": "emit", "port": "answer", "value": 1}
  },
  "legend": ["Receive one source bit and report that same bit."]
}
```

The example is a complete echo program, not a template. `head` is a zero-based position in the declared tape. All initially available data are visible in `tape`; secret or future data must not be inserted there.

The complete syntax is:

| Node | Exact fields after `op` |
|---|---|
| `seq` | `items`: a list of program nodes; the empty list does nothing |
| `write` | `bit`: literal integer 0 or 1 |
| `move` | `direction`: `"L"` or `"R"` |
| `emit` | `port`: literal native port name; `value`: 0, 1 or `"head"` |
| `if` | `test`; `zero`: program; `one`: program |
| `while` | `test`; `body`: program; repeats on a 1 test and exits on 0 |
| `halt` | No further fields |

A test is exactly `{"kind":"tape"}` or `{"kind":"input","port":"query"}` with the desired native port name. Every input test consumes a new bit. A while test is performed before every iteration, including its final zero test. Falling off the program reaches an implicit halt. Port names are nonempty printable nonspace ASCII strings of at most 128 characters. Unrecognized fields are rejected.

## Commands

The compiler uses only the Python standard library. Run from any directory by supplying the full script path, or from this directory:

```bash
python native_bit_compiler.py compile recurrence-native-program.json my-controller.json
python native_bit_compiler.py render my-controller.json my-worksheet.svg
python native_bit_compiler.py run my-controller.json recurrence-example-inputs.json --trace
python native_bit_compiler.py check
```

Input JSON maps port names to finite lists of literal bits. The lists are an execution environment, not additional program-accessible data. The interpreter releases one bit only when the corresponding input instruction executes. An exhausted or missing port yields `blocked_input`; the interpreter does not manufacture a value or silently treat it as zero. A step limit reports an unresolved execution, not an impossibility. The default limit is one million scalar transitions and can be set explicitly with `--max-steps`.

`run` returns every output bit, the source/input bits consumed, the final literal tape and head, and actual event order. `--trace` also returns each scalar instruction. It does not verify native mathematical correctness; the native proof is a separate obligation.

`check` is read-only. It checks the recurrence example's complete native formulas, retained witness, exact transition accounting, missing-information behavior, fixed tape boundary, every printed successor route, a glyph-level execution of the printed instructions, and port names containing misleading textual symbols. These checks supplement the general proof; they do not replace its unbounded quantifiers.

## Reading the delivered marks

The current state is the blue disk in an inset-square state rail; the tape head is the blue diamond on the separate head track. Both are actual geometric glyphs. Textual `R`, `0`, `1`, `B` or port names cannot impersonate these shapes.

Read the action beside the state disk. `W0/W1` writes a bit, `L/R` moves the head one bit position, `?T` branches on the head bit, and `?P=name` receives a bit from the named port. `!P=name:T` outputs the head bit; the suffix `0/1` outputs that literal bit. Execute it and retain its branch tag: 0/1 for a branch, `*` otherwise.

Return to the state disk, erase it while leaving its square, then scan right until the double-bar shape. Move one microcell right to the first branch slot. Inspect slots, moving three adjacent microcells between slots, until the matching tag is read (`B` matches either binary tag). Move one cell right and follow the vertical arrows to `<`. Then scan left to the inset-square rail and place the state disk there. The diagonal arrow relation implements the successor state; numeric state labels do not control the reading.

Locate a marker through the frame and a serpentine scan. No constant-cost ability to find an indexed cell is assumed. A tape move is two microcell moves between adjacent bit positions because each bit has a spacer. The four retained/work bits in the example are literal bits, not four unbounded integer registers.

## Complete costs

For a compiled controller of `Q` states, let `a` be the maximum of eight and the longest printed state/action label, `m=a+5`, `s` the allocated tape bits, and let the combined instruction/native legend have `ell` lines of maximum length `L`. The exact ruled size is

`W=max(m+3Q+2,2s+8,L+4)`, `H=3Q+8+ell`, `N=W*H`.

If literal read, literal write, adjacent movement and the fixed finite-control instruction steps each cost at most `c`, a complete sufficient execution bound is

`tau + 32*c*N*(t+1) + native_input_normalization + native_output_readback + external_effect_costs`.

Here `t` counts every scalar controller instruction, and `tau` prices the fixed reading instructions plus necessary native teaching. The coefficient prices full marker searches, action reads, all graphical routing, writes and head movement. The machine's one-bit port instructions account for scalar control; the actual native observation/communication cost is an additional external-effect cost. Terms already included in the supplied native algorithm are not charged a second time.

Preparation includes the native source/use formalization, proof invention and checking, realized primitive acquisition, native code elaboration, compilation, ruling/printing, source precomputation and teaching preparation. These are actual costs or supplied upper bounds. The compiler's JSON size or wall time is not a substitute for an unmeasured human preparation claim.

The renderer is uniform, but this bound is intentionally conservative. Correctness and finite resource sufficiency are the proved claims. No superiority over direct native reasoning, no optimality and no human reading speed follow from it.

## Scope and evidence

The mathematical coverage concerns causal, finitely communicated mathematical work with realized elementary computation and the stated reader primitives. Human insight, noticeability or learning needs its own native outcome criterion and reader evidence. A requested special visual relation needs to be part of the original promised use; outputting correct answers alone would not prove that separate promise.

The implementation is a complete compiler/interpreter/renderer for the stated bit-program language. It is not a proof assistant or an automated inventor of all native proofs. Elaborating a domain proof into the bit interface is explicit application mathematics and preparation work. Its graphics are fully determined once that native work and the original naming/timing/resource facts are supplied.
