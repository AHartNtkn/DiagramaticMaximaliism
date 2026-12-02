# Choose how an edit enforces a law

Describe a rewrite basis, a union of legal polyhedral regions, a discrete repair problem, or a law and resource ledger. The compiler returns a certificate for each declared operation and can render an offline workbench. For example, a rewrite request can ask for the fewest rules from its basis that normalize a finite monoid. A region request can ask for all closest legal edits under a chosen metric, including tied optima.

Select a metric, rewrite order, candidate budget and repair priorities appropriate to the task. Minimality and exhaustion apply to the corresponding class. A failed shortlex termination certificate alone leaves other termination measures open. [Input and output formats](SCHEMA.md) · [Exact guarantees by operation](CONTRACT.md)

Run from the repository root.

```sh
d=tools/engines/law_enforcement
python3 "$d/compiler.py" "$d/worlds/world1.json" --out /tmp/dm-laws.json --html /tmp/dm-laws.html
python3 "$d/checker.py" "$d/worlds/world1.json" /tmp/dm-laws.json
```
