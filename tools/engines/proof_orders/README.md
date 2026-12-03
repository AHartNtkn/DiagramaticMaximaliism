# Draw proof dependencies and compose demonstrations

Suppose a derivation is a path of labelled steps between named states. Two paths can end at the same state and establish the same judgment while recording different proofs. Give the permitted equations between paths. This compiler derives which compound steps can be expanded, which primitive events can exchange places, and which must precede others. Each graph represents a proof up to those equations. Arrows in the figure show immediate precedence. Following arrows composes precedences. A crossing or a vertex’s position within a row has no independent meaning.

## Follow a relay before and after sealing it

The relay has even, odd and sealed states. Before sealing, a burst has the proof equations `burst = flip pulse = pulse flip`. A flip changes parity. A pulse preserves it. Sealing is legal only at even parity. After sealing, both actions are legal, and the source gives no exchange law there. In the figure, the early pulse and flip can exchange. The late pulse and flip have a required order. Adding their exchange law to the sealed state makes the two displayed proofs equal without changing a single transition. [Source](examples/relay.json) · [Inspect the figure](examples/relay.svg)

From the repository root:

```sh
python3 tools/dm.py run proof_orders examples/relay.json /tmp/relay-proof.json --svg /tmp/relay-proof.svg
python3 tools/dm.py check proof_orders examples/relay.json /tmp/relay-proof.json
```

The checker reports the boundary `["odd", "sealed"]`, five vertices, and `equal_to_comparison: false`. The report gives the inferred phases and equations, the diagram for each segment, their glued diagram, one legal readback, and an optional second proof. A difference cites a boundary, a tag occurrence, or an ordered pair of tagged occurrences present on one side. Occurrence numbers start at zero within each tag.

## Supply a path presentation

Use an absolute path for a new source. Supply a JSON object with these fields.

| Field | Meaning |
| --- | --- |
| `states` | Distinct string names for the complete boundary states. |
| `transitions` | Triples `[source, action, target]` defining a partial deterministic transition table. Action names are strings. |
| `equations` | Records with `start` and word lists `left` and `right`. Each side must be legal and both must reach the same state. Proof equality is the least equivalence containing these equations in all typed prefix and suffix contexts. |
| `start`, `parts` | Initial state and a nonempty list of paths, each an array of action names. Segments are composed in order. Use `[[]]` for the identity proof. |
| `compare` | Optional array of actions from the same initial state. |

For each strongly connected component (phase), an internal action must be available everywhere in that phase. An exiting action may be partial. Within a phase the same local equations must be given at each state. The compiler tries nonempty acyclic definitions for compound actions from those equations. Two different primitives exchange when an expanded equation explicitly relates their two orders. All expanded equations must then follow using the inferred exchanges. Exits keep their place. On rejection, this admission procedure has exhausted its supported language. A presentation such as `aa = empty` may admit a different graphical calculus.

The medium supplies labelled vertices, reachability and boundary gluing. The source supplies proof identity through the equations. The engine derives the event labels and their allowed relations. Every accepted diagram has a legal representative, and the ordering of dependent events distinguishes exactly the inequivalent proofs at each boundary. To compose two accepted diagrams, join the last occurrence of each tag on the left to the first occurrence of each dependent tag on the right. This computes the joint order directly. A fixed legal prefix and suffix preserve distinctions in this fragment.

Searching definitions can be exponential. The expanded diagram can have exponentially many vertices compared with a short macro, and storing all dependent pairs can take quadratic space in the expanded length. Drawing only the immediately observable edges preserves reachability. The method gives no generally smallest drawing or claim about human reading time. [Theorem, independent trials and limits](../../../archive/docs/research/addressed/Q127.md)

## Read or glue graph input directly

The Python interface accepts a candidate with just `source`, `target`, `labels` and `edges` under a fixed presentation. Each label is a pair of phase index and action name. Edges use zero-based indices into the labels. They may include redundant transitive edges. Run from this directory after producing the relay report above.

```python
import json
from pathlib import Path
from interface import read_diagram
from orders import Compiler

compiler = Compiler(json.loads(Path("examples/relay.json").read_text()))
report = json.loads(Path("/tmp/relay-proof.json").read_text())
left, right = [read_diagram(compiler, graph) for graph in report["parts"]]
joint = compiler.compose(left, right)
print(compiler.decode(joint))
print(compiler.key(joint) == compiler.key(read_diagram(compiler, report["composite"])))
```

Here `read_diagram` checks intrinsic validity using the presentation and the candidate alone. The two checked factors can then be glued without reading back a word. Readback yields one allowed representative; a different topological traversal may yield another word for the same proof.
