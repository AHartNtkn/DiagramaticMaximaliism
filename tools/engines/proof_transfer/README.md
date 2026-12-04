# Carry an exchange argument between two subjects

Given two legal objects, which pieces can someone take from each to form a third? One useful instruction is to switch an entire connected group of choices together. A pair of bijections and two exact covers can give the same instruction although their native pieces have different meanings. If a junction couples incoming and returning parts, moving a whole group can still leave the resulting object invalid. The engine produces the group, the proof of why its choices are linked, the remaining constraints and a way to read the result back in the recipient’s terms. [Explore a junction](examples/junction.html)

## Work through a transfer

Run from the repository root with Python 3.10 or later. The launcher resolves example paths relative to this engine.

```sh
python3 tools/dm.py run proof_transfer produce examples/bijections.json /tmp/bijections.json
python3 tools/dm.py run proof_transfer lesson examples/bijections.json /tmp/bijections.json /tmp/lesson.json
python3 tools/dm.py run proof_transfer produce examples/covers.json /tmp/covers.json --lesson /tmp/lesson.json --html /tmp/covers.html
python3 tools/dm.py check proof_transfer examples/covers.json /tmp/covers.json --lesson /tmp/lesson.json --transport /tmp/covers.json.transport.json
python3 tools/dm.py run proof_transfer read-pins examples/covers.json /tmp/covers.json examples/cover-pins.json /tmp/cover-reading.json
```

The first object gives a bijection on four points. The other bijection exchanges two disjoint pairs. Taking a changed image from the second object also forces the other changed image on that pair. The equations for a total function and for using each output exactly once prove these equalities. The two groups may switch separately. [Bijection input](examples/bijections.json)

The recipient specifies five sites to cover exactly once with seven possible placements. Choosing **span** from the second cover forces **north** and excludes **pair** and **south**. Keeping **wrap** from the first cover excludes **west** and **far**. The resulting native cover is **span, north, wrap**. Open the generated HTML to choose either group, inspect its equality evidence and read the placements. The lesson file carries its donor source, certificate and bindings. The checker revalidates them before assessing how the same rules bind in the recipient. [Cover source](examples/covers.json) · [Required choices](examples/cover-pins.json)

## See where the instruction fails

```sh
python3 tools/dm.py run proof_transfer produce examples/junction.json /tmp/junction.json --lesson /tmp/lesson.json --html /tmp/junction.html
python3 tools/dm.py run proof_transfer read-pins examples/junction.json /tmp/junction.json examples/junction-pins.json /tmp/junction-reading.json
python3 tools/dm.py run proof_transfer check-reading examples/junction.json /tmp/junction.json examples/junction-pins.json /tmp/junction-reading.json
```

The two finished junction settings close or open every channel. The line from **approach** to **east** requires their settings to agree. The branch law is **east + north = return + canal**. Requesting an open approach while keeping both returns closed forces the left side to be at least one and the right to be zero. The reader can follow the equality group and inspect that balance to refuse the request. A free whole-group toggle would have been incorrect. [Junction source](examples/junction.json) · [Conflicting choices](examples/junction-pins.json)

`read-pins` uses equality propagation, bounds and one-unknown arithmetic with the displayed marks. It returns a legal interpretation, an explicit contradiction, or **undetermined**. If a partial request remains undetermined, `solve SOURCE CERTIFICATE PINS DECISION` tries the remaining quotient choices. Use `check SOURCE CERTIFICATE --decision DECISION` on the native command line, or the launcher's `check proof_transfer` route. A completion search can take exponential time.

## Specify a subject

Use version `fact-exchange/1`, with these JSON fields.

| Field | Meaning |
| --- | --- |
| `sorts`, `relations` | Lists of named individuals by sort, and the argument sorts for each named relation. A nonempty sort signature may use `"function": true`. The last sort contains the outputs and the function must have exactly one output for every input. |
| `facts` | One distinct fact ID for every native tuple of each relation, with fields `id`, `relation` and `args`. |
| `u`, `v` | Two complete dictionaries of Boolean facts, with values 0 or 1. Both interpretations must satisfy every law. A shared fact keeps its value throughout the exchange. |
| `laws` | Named formulas. Arithmetic allows integers, `fact`, `add`, `mul` by an integer, and `indicator` of a formula. Formulas allow Boolean constants, `eq`, `le`, `and`, `or`, `not` and `same` on named individuals of the same sort. |
| Pins | A separate dictionary of native fact IDs and the desired values 0 or 1. A bit on a diagram group selects the first or second object. Two native facts in that group can therefore have opposite truth values. |

The mathematical task and the meanings of facts, laws, objects and pins are supplied. The engine supplies five possible steps: restrict choices to the two objects, follow equalities, substitute one bit per group, test whether all group choices are free, and decode. It derives the bindings and their evidence from each subject. The fixed vocabulary limits which graphical arguments it can discover.

On integer-affine equalities, rational row reduction finds every equality of switch coordinates justified throughout the rational kernel. Each equality and remaining balance has a coefficient witness against the native rows. Boolean restrictions can imply additional equalities. For example, two binary numbers whose sum is twice a third must all agree. Use `produce --mode exact` to recover those equalities by enumerating legal Boolean switches. This also finds the finest independent partition of the residual relation. If a conjunction contains other supported formulas, the default producer selects exact enumeration. Enumeration and the output truth table may be exponential in the number of disputed facts.

`interfaces SOURCE OUTPUT` enumerates coordinate splits on small inputs. It checks whether the two projected relations reconstruct the original choices by joining on a *shared* boundary. On each lossless split it tests whether hiding a boundary bit can admit a pair of visible choices with no common underlying witness. It reports such a pair when one exists.

The checker replays equality witnesses, residual constraints, full-cube claims, failed toggles and selected readbacks against the input. The producer and checker share source evaluation and rational linear algebra. The reader model counts exact inspections and arithmetic. Human transfer and reading time need separate evidence. [Mathematical review](../../../archive/docs/research/addressed/Q142.md)
